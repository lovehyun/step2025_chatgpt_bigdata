# simple_chat.py
import os
from openai import OpenAI

# API 키 설정
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_chatgpt(question, model="gpt-4o-mini"):
    """ChatGPT에게 질문하고 응답을 받는 함수"""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": question}],
            temperature=0.7,
            max_tokens=800,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"오류 발생: {e}"

# 한 번만 사용자 입력 받고 호출
user_question = input("ChatGPT에게 물어볼 질문을 입력하세요: ").strip()
answer = ask_chatgpt(user_question)
print("\n답변:")
print(answer)
