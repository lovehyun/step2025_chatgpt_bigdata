# (9-1) OpenAI "JSON 출력" 테스트 기본 코드
# 파일: ch9_1_openai_json_smoke.py
# 목적: “모델이 JSON만 출력하고, 파싱이 되는지” 확인

import os, json, re
from dotenv import load_dotenv
from openai import OpenAI

def extract_first_json_object(text: str) -> str:
    """
    모델 출력에 앞말/코드펜스가 섞여도 첫 번째 JSON 객체({ ... })를 추출합니다.
    실패하면 원문 그대로 반환(디버깅용).
    """
    if not text:
        return text

    # ```json ... ``` 제거 시도
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)

    # 가장 첫 '{'부터 마지막 '}'까지 단순 추출(스모크용)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start:end+1]
    return text

def main():
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")

    client = OpenAI(api_key=api_key)

    prompt = """
반드시 JSON만 출력하세요. (다른 텍스트/설명/코드블록 금지)
스키마: {"keywords":[...], "sentiment":"positive|neutral|negative", "one_line_summary":"..."}
TEXT: "배송이 느렸지만 책 내용은 정말 좋았습니다."
""".strip()

    resp = client.responses.create(
        model=model,
        input=prompt,
        temperature=0.0,
    )

    raw = (resp.output_text or "").strip()
    print("RAW>>", repr(raw))  # 디버깅: 실제 응답 확인

    json_text = extract_first_json_object(raw)
    obj = json.loads(json_text)

    # 최소 스키마 확인(수업용)
    assert "keywords" in obj and "sentiment" in obj and "one_line_summary" in obj

    print("OK JSON:", obj)

if __name__ == "__main__":
    main()


# python ch9_1_openai_smoke.py
# RAW>> '{\n  "keywords": ["배송", "느림", "책", "내용", "좋다"],\n  "sentiment": "positive",\n  "one_line_summary": "배송이 느렸지만 책 내용은 정말 좋았습니다."\n}'
# OK JSON: {'keywords': ['배송', '느림', '책', '내용', '좋다'], 'sentiment': 'positive', 'one_line_summary': '배송이 느렸지만 책 내용은 정말 좋았습니다.'}
