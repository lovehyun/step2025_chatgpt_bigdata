# 12회차 실습 패키지

## 목표
- 1회 실행으로 **KPI → 그래프(3장) → Insight(API+이미지) → 최종 보고서(MD) → PDF**까지 자동 생성

## 실행
```bash
python ch12_0_run_all.py
```

## 환경변수(.env)
```
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-4o-mini
```

※ Insight 생성 단계는 OpenAI Responses API에 **텍스트 + 이미지(input_image)** 를 함께 전달합니다.
