# 14회차: 멀티 에이전트 자동화 실습 (Part 1 → Part 2)

- **Part 1 (p1)**: 기본 파이프라인(수집→정제→분석→리포트)
- **Part 2 (p2)**: 운영 시나리오(판매/입고/재고 상태 누적 → 시계열 KPI/Top Seller/재고 소진 곡선)

---

## 실행(최소 절차)

### 0) 설치
```bash
pip install -r requirements.txt
```

### 1) 최초 1회: 상태 초기화
```bash
python ch14_0_Setup_init_state.py
```

### 2) Part 1: 1회 실행
```bash
python ch14_5_Runner_baseline_once.py
```

### 3) Part 2: 가상 30일치 빠르게 생성
```bash
python ch14_p2_5_Runner_simulate_30_days.py
```

---

## “10분마다/1분마다” 주기 실행(운영처럼)

실제 운영에서는 스케줄러(cron/작업 스케줄러)가 아래 파일을 주기적으로 실행한다고 가정합니다.

```bash
python ch14_p2_4_Runner_ops_once.py
```

- 로그는 **실제 실행 시간(now)** 으로 찍힙니다.
- 결과 파일은 **가상일(virtual day)** 기준으로 `VYYYY-MM-DD` 폴더에 누적됩니다.

---

## 파이프라인 흐름(Collector 끝나면 Cleaner는 어떻게 도나?)

- 각 에이전트는 **입출력 계약(IO Contract)** 을 지킵니다.
- Runner가 **직접 다음 단계를 호출**합니다(프로세스 종료로 완료를 판단).
  - Collector → (raw HTML 생성)
  - Cleaner → (curated CSV 생성)
  - Analyzer → (지표/시각화 생성)
  - Reporter → (요약 리포트 생성)

즉 “다음 단계가 자동으로 감지”하는 구조가 아니라,
**Runner가 순서대로 실행**하는 구조입니다.

---

## 가상일/페이지 매핑

- 페이지: `page_n = 1 + (run_count % 50)` (1~50 순환)
- 가상일: `virtual_day = START_DATE + run_count * 1일`

---

## Top 1~3 “고정 도서” 재고 소진 곡선 기능

기본값은 **Top Seller(누적 판매량) 상위 3개**를 자동으로 선택합니다.

하지만, 강의 스토리텔링을 위해 “특정 도서 1~3권을 고정”할 수 있습니다.

- 설정 위치: `ch14_0_Config_common.py` 의 `fixed_depletion_title_keywords`
- 예:
  ```py
  fixed_depletion_title_keywords = ["Travel", "Mystery", "Poems"]
  ```

동작 규칙:
1) 지정 키워드(부분 문자열)로 제목을 매칭해 1~3개 URL을 선택
2) 부족하면 나머지는 Top Seller로 보충

결과:
- `fig/stock_depletion_top3.png`

---

## 산출물(대표)

### Part 1
- raw: `data/raw/VYYYY-MM-DD/page-N.html`
- curated: `data/curated/VYYYY-MM-DD/books.csv`
- report: `report/VYYYY-MM-DD_report.md`

### Part 2
- feature:
  - `data/feature/history_daily.csv`
  - `data/feature/top_sellers.csv`
  - `data/feature/history_product_stock.csv`
- fig:
  - `fig/daily_total_sold.png`
  - `fig/daily_soldout_count.png`
  - `fig/stock_depletion_top3.png`
- report:
  - `report/VYYYY-MM-DD_ops.md`
