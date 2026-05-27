from pathlib import Path
import fitz
import requests

def download_file(url: str, out_path: Path):
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    out_path.write_bytes(r.content)
    return out_path

def pdf_to_images(pdf_path: Path, out_root: Path):
    doc = fitz.open(pdf_path)
    out_dir = out_root / pdf_path.stem
    out_dir.mkdir(parents=True, exist_ok=True)
    images = []
    for i, page in enumerate(doc, start=1):
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        img_path = out_dir / f"page_{i:03d}.png"
        pix.save(str(img_path))
        images.append(img_path)
    return images