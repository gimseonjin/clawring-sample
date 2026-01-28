# books.toscrape 크롤러

[books.toscrape.com](https://books.toscrape.com/) 사이트의 책 정보를 수집하는 Python 크롤러입니다.

## 수집 항목

- **제목** (title)
- **가격** (price, £ 제외 숫자)
- **재고** (availability, 예: In stock)
- **평점** (rating, 1~5)
- **상세 페이지 URL** (url)

결과는 `output/books.csv`에 UTF-8 BOM CSV로 저장됩니다.

## 요구사항

- Python 3.10+
- `requests`, `beautifulsoup4`

## 설치 및 실행

```bash
# 가상환경 생성 (선택)
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 크롤러 실행
python crawler.py
```

실행 시 1~50페이지를 순회하며 전체 약 1,000권을 수집합니다. 페이지당 1초 대기로 사이트 부하를 줄입니다.

## 프로젝트 구조

```
crawling/
├── crawler.py       # 크롤러 메인 스크립트
├── requirements.txt
├── README.md
└── output/
    └── books.csv    # 수집 결과 (실행 후 생성)
```

## 참고

- [books.toscrape](https://books.toscrape.com/)는 웹 스크래핑 연습용 데모 사이트입니다.
- 가격·평점 등은 데모용 랜덤 값이며 실제 상품 정보가 아닙니다.
# clawring-sample
