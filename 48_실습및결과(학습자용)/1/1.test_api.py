# test_api.py
import os
from openai import OpenAI

# API 키 설정
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 간단한 API 호출
try:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user", "content":"Hello, ChatGPT!"}],
    )
    print("API 연결 성공!")
    print(f"응답: {response.choices[0].message.content}")
except Exception as e:
    print(f"오류 발생: {e}")
