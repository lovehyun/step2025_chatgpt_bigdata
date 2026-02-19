## 실행 방법

### 0) 수동 확인(데이터 디렉토리들 초기화)
```bash
python -m agents.common.ch14_0_Setup_init_state
```

### 1) Part 1(기초) 실행
```bash
python run.py --pipeline basic --mode local --interval 10 --runs 5
```

### 2) Part 2(확장/운영) 실행
```bash
python run.py --pipeline extended --mode local --interval 10 --runs 5
```

- 프로젝트는 `data/`, `logs/`, `report/`, `fig/`, `state/` 를 상대경로로 사용하므로 **프로젝트 루트에서 실행**하는 것을 전제로 합니다.
- 스크립트 본문(파일명)은 교재 설명과 맞추기 위해 그대로 유지하고, 실행/임포트 경로만 `agents/` 패키지 구조로 정리했습니다.

---

# 14회차: 멀티 에이전트 기반 분석 자동화

이 실습은 **“수집 → 정제 → 분석 → 리포트”** 흐름을
하나의 거대한 프로그램이 아니라 **역할이 분리된 여러 스크립트(에이전트)**로 구성해서,
운영처럼 **반복 실행(배치/cron)**까지 경험하는 것이 목적입니다.

---

## 1) 실행 모드: 하나로 통일 (`--mode`)
이 패키지의 모드는 **하나만** 있습니다. (헷갈리지 않게 통일)

- `--mode local` : 실제 URL을 호출하지 않고, 로컬의 `books_100.csv`로 실습(기본)
- `--mode real`  : 실제 사이트(URL)에서 수집(확장/운영)

> `local == 로컬 CSV`, `real == 실제 URL`  
> (이 한 가지 값이 **수집 방식 + 로그 prefix**까지 모두 결정합니다.)

---

## 2) 로그 정책 (운영처럼 “진짜 로그”)
- 로그 파일명은 실행 시작 시각 기준으로 **1개 생성**되고,
- 그 파일에 **성공/실패/진행률/경고**가 **계속 누적(append)** 됩니다.

예)
- `logs/run_LOCAL_YYYYMMDD_HHMMSS.txt`
- `logs/run_REAL_YYYYMMDD_HHMMSS.txt`

로그에는 다음이 들어갑니다.
- `RUN START / RUN DONE`
- 단계별 시작/완료(진행률)
- 에러/트레이스(필요 최소)
- 데이터 저장 경로(어느 가상일/어느 파일인지)
- `Unknown Title` 같은 경고(WARN)

---

## 3) 가상일(VYYYY-MM-DD)과 실제시간(REAL)
- 데이터 폴더는 **가상일** 기준으로 쌓입니다.
- 로그는 **실제 실행 시간** 기준으로 남습니다.

---

## 4) 폴더 구조와 의미 (raw / curated / feature)
```
data/
  raw/VYYYY-MM-DD/page-n.csv
  curated/VYYYY-MM-DD/books.csv
  feature/VYYYY-MM-DD/daily_stats.csv, history_basic_kpi.csv, top_sellers.csv ...
report/
logs/
```

### raw
- “원본(증거)” 저장소입니다.
- 나중에 파서/정제 로직이 바뀌어도 **다시 정제 재생산**할 수 있게 남겨둡니다.

### curated
- 분석/리포트가 **바로 믿고 쓰는 표준 데이터**입니다.
- raw에서 필요한 컬럼만 뽑고 타입을 맞추고, (Part2에서는) **판매/재고 시뮬레이션 값**까지 확정합니다.

### feature
- curated로부터 계산된 **지표/요약/TopN/그래프 입력** 같은 산출물입니다.

---

## 5) OpenAI API Key 로딩
LLM 인사이트(선택)는 `.env`의 `OPENAI_API_KEY`를 읽습니다.

- 모든 스크립트는 `load_dotenv()`를 통해 환경변수를 읽도록 되어 있습니다.
- 키가 없거나 호출이 실패하면 리포트에 다음처럼 표기합니다.
  - `(OPENAI_API_KEY 미설정 또는 호출 실패로 LLM 인사이트 생략)`

---

# 6) 파일별 컨셉/기능 설명

## 공통
### `ch14_0_Config_common.py`
- 전역 설정(CFG)을 제공합니다.
- `PIPELINE_MODE(local/real)`과 경로 규칙을 한 곳에서 관리합니다.
- 로그 파일은 `RUN_LOG_FILE`(있으면)로 공유합니다.

### `ch14_0_Utils_common.py`
- 날짜/경로/JSON 상태 저장, 표준 로그 함수가 있습니다.
- 운영 자동화에서 **“로그가 핵심”**이므로, 여기서 포맷을 통일합니다.

### `ch14_0_Setup_init_state.py`
- 실습 시작 전 1회 실행
- `state/run_state.json`, `state/inventory_state.json` 같은 상태 파일을 초기화합니다.

---

## Part 1: 기본 파이프라인(하루치 1회 실행)
### `ch14_1_Collector_collect_raw_page_chunk.py`
- **수집 에이전트**
- local 모드에서는 `books_100.csv`를 chunk로 잘라 “페이지”처럼 저장합니다.
- 결과: `data/raw/VYYYY-MM-DD/page-n.csv`

### `ch14_2_Cleaner_make_curated_basic.py`
- **정제 에이전트(기본)**
- raw를 표준 스키마로 정리하여 curated를 만듭니다.
- 결과: `data/curated/VYYYY-MM-DD/books.csv`

### `ch14_3_Analyzer_basic_kpi_and_charts.py`
- **분석 에이전트(기본 KPI)**
- curated를 기반으로 일자 KPI와 기본 그래프/CSV를 생성합니다.
- float 출력은 `%.3f`로 정리합니다.

### `ch14_4_Reporter_daily_basic.py`
- **리포트 에이전트(기본)**
- KPI 결과를 사람이 읽을 수 있는 형태로 요약합니다.

### `ch14_5_Runner_once_basic.py`
- Part 1을 **하루치 1회 실행**합니다.
- collector → cleaner → analyzer → reporter 순서로 실행합니다.

### `ch14_6_Daemon_run_interval_like_cron.py`
- Part 1을 **interval(초) 간격으로 반복 실행**합니다.
- “cron이 없는 환경에서 cron처럼” 돌리는 데몬입니다.

---

## Part 2: 운영 시나리오(판매/재고 반영 + Ops 리포트)
### `ch14_12_Cleaner_make_curated_with_sales_stock.py`
- **운영용 정제 에이전트**
- curated를 만들면서 `sold_qty`, `stock_now`를 시뮬레이션으로 부착합니다.
- `Unknown Title`은 숨기지 않고 경고로 남기되,
  정상 데이터면 title이 inventory_state에 저장되어 재발하지 않도록 보강되어 있습니다.

### `ch14_13_Analyzer_timeseries_topN_and_depletion_graphs.py`
- 운영 관점 지표(누적 Top Seller, 소진 등)를 계산합니다.
- `history_basic_kpi.csv` 같은 시계열 CSV는 float_format을 적용해 깔끔하게 저장합니다.

### `ch14_14a_Reporter_daily_ops.py`
- 일간 운영 리포트를 생성합니다.

### `ch14_14b_Reporter_weekly_llm_insights.py`
- 7일 단위 요약 + (선택) LLM 인사이트를 생성합니다.

### `ch14_15_Runner_once_ops.py`
- Part 2를 **하루치 1회 실행**합니다.
- collector → cleaner_ops → analyzer_ops → reporter_ops → weekly 순서입니다.

### `ch14_16_Daemon_run_ops_interval_like_cron.py`
- Part 2를 interval(초) 간격으로 반복 실행합니다.
- “운영 리포트 자동 생성”을 반복 실행으로 경험합니다.

---

# 7) 실행 예시

## 초기화(1회)
```bash
python ch14_0_Setup_init_state.py
```

## Part 1: 하루치 1회 실행
```bash
python ch14_5_Runner_once_basic.py --mode local
```

## Part 1: 반복 실행(데몬)
```bash
python ch14_6_Daemon_run_interval_like_cron.py --mode local --interval 1 --runs 20
```

## Part 2: 하루치 1회 실행
```bash
python ch14_15_Runner_once_ops.py --mode local
```

## Part 2: 반복 실행(데몬)
```bash
python ch14_16_Daemon_run_ops_interval_like_cron.py --mode local --interval 1 --runs 20
```


## (옵션) Part2 그래프 생성
- Part2 분석기(`ch14_13_...`)는 **기본은 CSV만 생성**합니다. (matplotlib이 느리거나 없는 환경 대비)
- 그래프가 필요하면 아래처럼 `--plots` 옵션으로 실행하세요.

```bash
python ch14_13_Analyzer_timeseries_topN_and_depletion_graphs.py --plots
```
