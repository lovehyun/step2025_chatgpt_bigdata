# ch8_1_openai_smoke.py
# (8-1) OpenAI API 테스트 기본 코드
# 파일: ch8_1_openai_smoke.py
# 목적: 키/모델/SDK가 정상인지 "한 번" 확인

# pip install openai python-dotenv pandas numpy

import os
from dotenv import load_dotenv
from openai import OpenAI

def main():
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set (.env 확인)")

    client = OpenAI(api_key=api_key)

    resp = client.responses.create(
        model=model,
        input="한 문장으로만: OpenAI API 연결 테스트 성공이라고 말해줘."
    )

    print(resp.output_text.strip())

if __name__ == "__main__":
    main()
