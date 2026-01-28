"""
books.toscrape.com 크롤러
책 제목, 가격, 재고, 평점, 상세 링크를 수집하여 CSV로 저장합니다.
"""

import csv
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
DELAY_SECONDS = 1.0  # 요청 간 대기 (사이트 부하 방지)


def fetch_page(url: str) -> BeautifulSoup | None:
    """URL을 GET하고 BeautifulSoup 객체를 반환합니다."""
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding or "utf-8"
        return BeautifulSoup(resp.text, "html.parser")
    except requests.RequestException as e:
        print(f"[에러] {url}: {e}")
        return None


def parse_rating(class_names: list[str]) -> str:
    """star-rating One/Two/Three/Four/Five → 1~5 문자열로 변환."""
    mapping = {"One": "1", "Two": "2", "Three": "3", "Four": "4", "Five": "5"}
    for c in (class_names or []):
        if c in mapping:
            return mapping[c]
    return ""


def parse_price(text: str) -> str:
    """£51.77 같은 문자열에서 숫자만 추출 (또는 그대로 반환)."""
    m = re.search(r"£([\d.]+)", text)
    return m.group(1) if m else text.strip()


def extract_books(soup: BeautifulSoup, page_url: str) -> list[dict]:
    """한 페이지에서 책 정보를 추출합니다."""
    books = []
    base = urljoin(page_url, ".")

    for article in soup.select("article.product_pod"):
        h3 = article.select_one("h3 a")
        if not h3:
            continue

        title = (h3.get("title") or h3.get_text()).strip()
        detail_path = h3.get("href") or ""
        detail_url = urljoin(base, detail_path) if detail_path else ""

        price_el = article.select_one("p.price_color")
        price = parse_price(price_el.get_text()) if price_el else ""

        avail_el = article.select_one("p.availability")
        availability = (avail_el.get_text()).strip() if avail_el else ""

        rating_el = article.select_one("p.star-rating")
        rating = parse_rating(rating_el.get("class", [])) if rating_el else ""

        books.append({
            "title": title,
            "price": price,
            "availability": availability,
            "rating": rating,
            "url": detail_url,
        })

    return books


def get_next_page_url(soup: BeautifulSoup, current_url: str) -> str | None:
    """다음 페이지 링크를 반환합니다. 없으면 None."""
    next_ = soup.select_one('li.next a')
    if not next_ or not next_.get("href"):
        return None
    base = urljoin(current_url, ".")
    return urljoin(base, next_["href"])


def crawl_all(output_path: Path) -> int:
    """
    전체 목록을 크롤링하고 CSV로 저장합니다.
    반환: 수집한 책 권수
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    all_books = []
    url = BASE_URL
    page_num = 1

    while url:
        print(f"페이지 {page_num} 크롤링: {url}")
        soup = fetch_page(url)
        if not soup:
            break

        books = extract_books(soup, url)
        all_books.extend(books)
        print(f"  → {len(books)}권 수집 (누적: {len(all_books)}권)")

        url = get_next_page_url(soup, url)
        page_num += 1

        if url and DELAY_SECONDS > 0:
            time.sleep(DELAY_SECONDS)

    if not all_books:
        print("수집된 데이터가 없습니다.")
        return 0

    fieldnames = ["title", "price", "availability", "rating", "url"]
    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_books)

    print(f"\n저장 완료: {output_path} ({len(all_books)}권)")
    return len(all_books)


def main() -> None:
    output_path = OUTPUT_DIR / "books.csv"
    crawl_all(output_path)


if __name__ == "__main__":
    main()
