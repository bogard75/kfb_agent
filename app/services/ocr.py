from pathlib import Path
from openai import OpenAI
import base64
from app.core.config import LM_STUDIO_BASE_URL, LM_STUDIO_API_KEY, LM_STUDIO_MODEL

client = OpenAI(base_url=LM_STUDIO_BASE_URL, api_key=LM_STUDIO_API_KEY)

def ocr_page(image_path):
    prompt = (
        "이 이미지는 PDF의 한 페이지다. "
        "이미지 안의 텍스트를 한국어 기준으로 정확하게 OCR해서, "
        "레이아웃을 최대한 유지한 채 순수 텍스트만 반환해라. "
        "표가 있으면 표 구조를 텍스트로 재현해라."
    )
    img_p = Path(image_path)
    b64 = base64.b64encode(img_p.read_bytes()).decode("utf-8")
    
    try:
        resp = client.chat.completions.create(
            model=LM_STUDIO_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
                    ],
                }
            ],
            temperature=0
        )
        return resp.choices[0].message.content
    except Exception as e:
        print(f"OCR failed for {image_path}: {e}")
        return f"[OCR Error: {e}]"

def ocr_images(image_paths):
    return [{"image": str(p), "text": ocr_page(p)} for p in image_paths]
