# 14회차: 멀티 에이전트 기반 분석 자동화(난이도 낮게)

## 핵심 컨셉(수업 포인트)
- 큰 프로그램 1개를 만들지 않고, **역할(에이전트)을 4개로 분리**합니다.
  - Collector → Cleaner → Analyzer → Reporter
- 각 파일은 **한 가지 기능만** 하고, 파일로 바통을 넘깁니다(입·출력 계약).
- 실행 주기는 10분이든 1시간이든 상관 없이, 실행 1회 = **가상 1일(virtual_day)** 로 기록합니다.

## 설치
```bash
pip install -r requirements.txt
```

## 실행(1회 = 가상 1일)
```bash
python ch14_5_run_all.py
```

## 산출물(예시)
- Raw(원본 보존): `data/raw/VYYYY-MM-DD/page-1.html ...`
- Curated(정제 CSV): `data/curated/VYYYY-MM-DD/books.csv`
- Feature(분석 산출물): `data/feature/VYYYY-MM-DD/kpi_snapshot.csv`, `top_category.csv`
- Fig(그래프): `fig/VYYYY-MM-DD_price_distribution.png`, `fig/VYYYY-MM-DD_rating_distribution.png`
- Report(문서): `report/VYYYY-MM-DD_report.md`
- State(가상 일자): `data/state.json`
- Error log: `logs/error_*.log`

## (선택) 10분마다 자동 실행(Windows 예: 작업 스케줄러 / macOS/Linux: cron)
cron 예시(매 10분):
```bash
*/10 * * * * cd /path/to/project && /usr/bin/python3 ch14_5_run_all.py >> logs/cron.log 2>&1
```

## 확장 포인트(다음 단계)
- Cleaner에서 상세 페이지까지 들어가 category/stock을 "진짜 값"으로 채우기
- Reporter의 Insight를 규칙 기반 → LLM 기반으로 교체(근거는 KPI/차트로 제한)
