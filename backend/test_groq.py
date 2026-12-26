from app.core.config import settings
from groq import Groq

print("API key configured:", bool(settings.GROQ_API_KEY))
print("Groq model:", settings.GROQ_MODEL)

if not settings.GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY missing!")

client = Groq(api_key=settings.GROQ_API_KEY)

response = client.chat.completions.create(
    model=settings.GROQ_MODEL,
    messages=[
        {
            "role": "user",
            "content": "Reply with exactly: AgentScope Groq connection successful"
        }
    ],
    temperature=0
)

print("\nGroq response:")
print(response.choices[0].message.content)

print("\nGroq API connection successful!")