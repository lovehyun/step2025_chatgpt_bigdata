# 13회차: 데이터 생성기(기본→규칙→시나리오→노이즈→저장→검증)

## 실행
```bash
cd ch13
python scripts/ch13_0_run_all.py
```

## 결과물
- `data/ch13_generated_raw.csv`
- `data/ch13_generated_final.csv`
- `fig/ch13_price_distribution.png`
- `fig/ch13_rating_distribution.png`

## 필요 패키지
```bash
pip install pandas numpy matplotlib
```

## 파일별 목적(단일 기능)
- `scripts/ch13_1_define_schema.py` : 스키마/공통 설정 정의
- `scripts/ch13_2_generate_basic_random.py` : 완전 랜덤 데이터 생성(출발점)
- `scripts/ch13_3_generate_rule_based.py` : 규칙 기반(카테고리별 가격/평점/재고) 반영
- `scripts/ch13_4_generate_scenario.py` : 시나리오(가설) 심기
- `scripts/ch13_5_add_noise_bias.py` : 노이즈/결측/이상치 주입
- `scripts/ch13_6_save_dataset.py` : 최종 파일명 고정 및 최소 정리
- `scripts/ch13_7_quick_validation.py` : 가격/평점 분포 그래프 생성
- `scripts/ch13_0_run_all.py` : 전체 순서 실행
