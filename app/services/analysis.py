from pathlib import Path
import pandas as pd
import matplotlib
# Use non-interactive backend for thread-safety in FastAPI
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import platform

# Configure Matplotlib for Korean fonts
if platform.system() == 'Windows':
    plt.rcParams['font.family'] = 'Malgun Gothic'
elif platform.system() == 'Darwin':
    plt.rcParams['font.family'] = 'AppleGothic'
else:
    plt.rcParams['font.family'] = 'NanumGothic'
plt.rcParams['axes.unicode_minus'] = False

def build_trend(ocr_items, out_csv: Path, out_png: Path):
    rows = []
    for item in ocr_items:
        text = item.get("text", "")
        rows.append({
            "year": item["year"],
            "page": item["page"],
            "chars": len(text),
            "risk_hits": text.count("리스크") + text.lower().count("risk")
        })
    
    if not rows:
        # Create empty files and return empty df to prevent crash
        yearly = pd.DataFrame(columns=["year", "pages", "avg_chars", "risk_hits"])
        yearly.to_csv(out_csv, index=False)
        plt.figure(figsize=(10, 5))
        plt.title("분석할 데이터가 없습니다.")
        plt.tight_layout()
        plt.savefig(out_png, dpi=170)
        plt.close()
        return yearly

    df = pd.DataFrame(rows)
    yearly = df.groupby("year", as_index=False).agg(
        pages=("page", "count"),
        avg_chars=("chars", "mean"),
        risk_hits=("risk_hits", "sum")
    )
    yearly.to_csv(out_csv, index=False)

    plt.figure(figsize=(10, 5))
    plt.plot(yearly["year"], yearly["risk_hits"], marker="o", label="리스크 키워드 수")
    plt.plot(yearly["year"], yearly["avg_chars"], marker="o", label="페이지당 평균 문자 수")
    plt.title("은행별 리스크관리 현황 추이")
    plt.xlabel("Year")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_png, dpi=170)
    plt.close()
    return yearly
