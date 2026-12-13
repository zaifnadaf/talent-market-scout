from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

try:
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        max_tokens=30
    )

    response = llm.invoke(
        "Reply with: OpenAI connection successful."
    )

    print("SUCCESS:", response.content)

except Exception as e:
    print("CONNECTION FAILED:", str(e))
