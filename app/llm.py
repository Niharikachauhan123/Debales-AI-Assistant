from groq import Groq
from app.config import GROQ_API_KEY, GROQ_MODEL


def call_llm(prompt: str, temperature: float = 0.2, max_tokens: int = 800) -> str:
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")

    client = Groq(api_key=GROQ_API_KEY)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a precise assistant. Avoid hallucination and follow instructions strictly.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )

    return response.choices[0].message.content.strip()
