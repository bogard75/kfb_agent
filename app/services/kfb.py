from bs4 import BeautifulSoup
from urllib.parse import urljoin
import requests
from app.core.config import KFB_SEARCH_URL

def discover_pdf_links(keyword="리스크관리 현황"):
    html = requests.get(KFB_SEARCH_URL, timeout=30).text
    soup = BeautifulSoup(html, "lxml")
    links = []
    for a in soup.select("a[href]"):
        href = a["href"]
        text = " ".join(a.get_text(" ", strip=True).split())
        if keyword in text or "리스크" in text:
            full = urljoin(KFB_SEARCH_URL, href)
            if "download.php" in full or full.lower().endswith(".pdf"):
                links.append({"title": text, "url": full})
    return links