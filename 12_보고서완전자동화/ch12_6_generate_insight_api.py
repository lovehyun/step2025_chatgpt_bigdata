# ch12_6_generate_insight_api.py
# 12회차: (핵심) 그래프+근거데이터를 API에 전달하여 Insight 자동 생성
#
# 목적(강의자료 관점):
# - 11회차에서는 사람이 Insight(메시지/근거/액션)를 채웠습니다.
# - 12회차에서는 KPI/집계표 + 그래프(이미지)를 함께 모델에 입력해 Insight를 자동으로 만듭니다.
#
# 입력:
#   - data/ch12_kpi_snapshot.csv
#   - data/ch12_summary_by_category.csv
#   - fig/ch12_*.png (3장)
#   - prompts/ch12_insight_prompt.md
# 출력:
#   - report/ch12_insight.json
#
# 환경변수(.env):
#   OPENAI_API_KEY=...
#   OPENAI_MODEL=gpt-4o-mini   (기본값)
#
# 실행:
#   python scripts/ch12_6_generate_insight_api.py

import os
import json
import base64
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv

# OpenAI 공식 SDK
from openai import OpenAI


def b64_data_url(path: str) -> str:
    # 파일 확장자에 따라 MIME 추정(수업에서는 png만 쓰는 것으로 가정)
    ext = os.path.splitext(path)[1].lower().strip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def main():
    load_dotenv()  # 사용자 선호: 항상 포함
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY 가 없습니다. .env 또는 환경변수를 설정하세요.")

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    kpi = pd.read_csv("data/ch12_kpi_snapshot.csv").iloc[0].to_dict()
    by_cat = pd.read_csv("data/ch12_summary_by_category.csv").head(10)

    # 근거 데이터(텍스트) 구성: 너무 길게 보내지 않기 위해 Top-10만 요약
    cat_lines = []
    for _, r in by_cat.iterrows():
        cat_lines.append(
            f"- {r['category']}: books={int(r['books'])}, avg_price={float(r['avg_price_gbp']):.2f}, avg_rating={float(r['avg_rating']):.2f}, high_ratio={float(r['high_ratio']):.3f}"
        )
    evidence_text = "\n".join([
        "## KPI Snapshot",
        json.dumps(kpi, ensure_ascii=False),
        "",
        "## Top-10 Category Summary",
        "\n".join(cat_lines),
        "",
        "## Notes",
        f"- generated_at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    ])

    prompt = open("prompts/ch12_insight_prompt.md", "r", encoding="utf-8").read()

    # 그래프 3장을 vision 입력으로 함께 전달
    img_price = b64_data_url("fig/ch12_price_distribution.png")
    img_cat   = b64_data_url("fig/ch12_category_top10.png")
    img_rate  = b64_data_url("fig/ch12_rating_distribution.png")

    client = OpenAI(api_key=api_key)

    resp = client.responses.create(
        model=model,
        input=[{
            "role": "user",
            "content": [
                {"type": "input_text", "text": prompt + "\n\n[근거 데이터]\n" + evidence_text},
                {"type": "input_image", "image_url": img_price},
                {"type": "input_image", "image_url": img_cat},
                {"type": "input_image", "image_url": img_rate},
            ],
        }],
        # 보고서 문장은 흔들리면 곤란하니 보수적으로
        temperature=0.2,
    )

    text = resp.output_text.strip()

    # 모델이 JSON만 내도록 요구했지만, 혹시 앞/뒤에 잡텍스트가 붙으면 JSON만 추출
    m = None
    try:
        data = json.loads(text)
    except Exception:
        m = __import__("re").search(r"\{.*\}", text, flags=__import__("re").DOTALL)
        if not m:
            raise RuntimeError("모델 출력에서 JSON을 찾지 못했습니다:\n" + text)
        data = json.loads(m.group(0))

    os.makedirs("report", exist_ok=True)
    out_path = "report/ch12_insight.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("OK saved:", out_path)


if __name__ == "__main__":
    main()
