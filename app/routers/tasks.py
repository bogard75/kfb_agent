import json
import re
from pathlib import Path
from fastapi import APIRouter, HTTPException
from app.core.config import BASE_DIR, PDF_DIR, IMAGE_DIR, OCR_DIR, REPORT_DIR, OUTPUT_DIR, OBSIDIAN_VAULT_PATH
from app.services.files import read_json, write_text, safe_name
from app.services.kfb import discover_pdf_links
from app.services.pdf_tools import download_file, pdf_to_images
from app.services.ocr import ocr_images
from app.services.analysis import build_trend
from app.services.obsidian import write_note
from app.services.blog import publish_blog

router = APIRouter(prefix="/tasks", tags=["tasks"])

def build_year_markdown(year, pdf_path, ocr_items, trend_row, chart_path):
    preview = []
    for item in ocr_items[:2]:
        preview.append(f"### Page {item['page']}\n\n```text\n{item['text'][:4000]}\n```")
    preview_text = "\n\n".join(preview)
    return f"""# 은행별 리스크관리 현황 {year}

## 원본
- PDF: `{pdf_path.name}`

## 분석 요약
- 페이지 수: {int(trend_row['pages'])}
...
- 리스크 키워드 합계: {int(trend_row['risk_hits'])}
- 평균 문자 수: {trend_row['avg_chars']:.2f}

## 그래프
- 저장 파일: `{chart_path.name}`

## OCR 샘플
{preview_text}
"""

def load_sources():
    p = BASE_DIR / "sources.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if data:
                return data
        except Exception:
            pass
    return []

@router.post("/discover")
def task_discover():
    try:
        links = discover_pdf_links()
        return {"count": len(links), "items": links}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to discover links: {str(e)}")

@router.post("/run-pipeline")
def run_pipeline():
    sources = load_sources()
    if not sources:
        sources = discover_pdf_links()

    if not sources:
        return {"status": "no_sources_found"}

    all_ocr = []
    year_map = {}

    for src in sources:
        # Handle both local JSON structure and crawler return structure gracefully
        title = src.get("title", "Unknown Title")
        url = src.get("pdf_url") or src.get("url")
        
        if not url:
            continue
            
        # Parse or default the year
        year_val = src.get("year")
        if year_val is None:
            # Extract 4 digit year from title
            match = re.search(r"(20\d{2})", title)
            if match:
                year = int(match.group(1))
            else:
                year = 2024  # Fallback year
        else:
            try:
                year = int(year_val)
            except ValueError:
                year = 2024

        pdf_name = f"{year}_{safe_name(title)}.pdf"
        pdf_path = PDF_DIR / pdf_name
        
        try:
            download_file(url, pdf_path)
            images = pdf_to_images(pdf_path, IMAGE_DIR)
            ocr = ocr_images(images)

            year_items = []
            for idx, item in enumerate(ocr, start=1):
                year_items.append({"year": year, "page": idx, "text": item["text"]})
                all_ocr.append({"year": year, "page": idx, "text": item["text"]})

            year_map[year] = {"pdf": pdf_path, "images": images, "ocr": year_items}

            year_ocr_path = OCR_DIR / f"{year}_ocr.json"
            write_text(year_ocr_path, json.dumps(year_items, ensure_ascii=False, indent=2))
        except Exception as e:
            print(f"Failed to process source {title}: {e}")
            continue

    if not all_ocr:
        return {"status": "no_data_processed"}

    trend_csv = OUTPUT_DIR / "trend.csv"
    trend_png = OUTPUT_DIR / "trend.png"
    summary = build_trend(all_ocr, trend_csv, trend_png)

    drafts = {}
    for _, row in summary.iterrows():
        year = int(row["year"])
        if year not in year_map:
            continue
        md = build_year_markdown(
            year=year,
            pdf_path=year_map[year]["pdf"],
            ocr_items=year_map[year]["ocr"],
            trend_row=row.to_dict(),
            chart_path=trend_png
        )
        note_path = write_note(OBSIDIAN_VAULT_PATH, year, md)
        draft_path = OUTPUT_DIR / f"{year}_draft.md"
        write_text(draft_path, md)
        drafts[year] = {"note": str(note_path), "draft": str(draft_path)}

    blog_body = "# 은행별 리스크관리 현황 연도별 분석\n\n"
    blog_body += f"![trend]({trend_png.name})\n\n"
    for _, row in summary.iterrows():
        blog_body += f"- {int(row['year'])}: 리스크 키워드 {int(row['risk_hits'])}, 평균 문자수 {row['avg_chars']:.1f}\n"

    try:
        publish_blog("은행별 리스크관리 현황 연도별 분석", blog_body)
    except Exception as e:
        print(f"Failed to publish blog: {e}")

    return {
        "years": summary.to_dict(orient="records"),
        "trend_csv": str(trend_csv),
        "trend_png": str(trend_png),
        "drafts": drafts
    }
