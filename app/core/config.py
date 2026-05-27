import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PDF_DIR = DATA_DIR / "pdf"
IMAGE_DIR = DATA_DIR / "images"
OCR_DIR = DATA_DIR / "ocr"
REPORT_DIR = DATA_DIR / "reports"
OUTPUT_DIR = BASE_DIR / "output"
OBSIDIAN_VAULT_PATH = Path(os.getenv("OBSIDIAN_VAULT_PATH", str(BASE_DIR / "obsidian_vault")))
LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_BASE_URL", "http://localhost:1234/v1")
LM_STUDIO_API_KEY = os.getenv("LM_STUDIO_API_KEY", "lm-studio")
LM_STUDIO_MODEL = os.getenv("LM_STUDIO_MODEL", "gemma-4-e4b")
NAVER_ACCESS_TOKEN = os.getenv("NAVER_ACCESS_TOKEN", "")
KFB_SEARCH_URL = os.getenv("KFB_SEARCH_URL", "https://m.kfb.or.kr/publicdata/data_other.php")

for p in [
    RAW_DIR, PDF_DIR, IMAGE_DIR, OCR_DIR, REPORT_DIR, OUTPUT_DIR,
    OBSIDIAN_VAULT_PATH / "KFB_Risk_Reports"
]:
    p.mkdir(parents=True, exist_ok=True)
