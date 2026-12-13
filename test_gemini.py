from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from config.settings import GEMINI_MODEL

load_dotenv()

try:
    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        max_output_tokens=50
    )

    response = llm.invoke(
        "Reply with: Gemini connection successful."
    )

    print("SUCCESS:", response.content)

except Exception as e:
    print("CONNECTION FAILED:", str(e))
