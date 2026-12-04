
from groq import Groq
from flask import current_app


def generate_code(prompt):
    """Generate coding responses using Groq."""

    if not prompt or not prompt.strip():
        raise ValueError("Please enter a coding instruction.")

    api_key = current_app.config.get("GROQ_API_KEY")

    if not api_key:
        raise ValueError("Groq API key is missing.")

    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": """
You are CodePilot, an advanced AI coding assistant.

Your responsibilities:
1. Generate clear and correct code.
2. Explain the important parts.
3. Debug code and explain errors.
4. Suggest code improvements.
5. Generate unit tests when requested.
6. Never claim that code was tested unless it was actually tested.
7. Never include API keys or passwords in generated code.
8. Never execute code yourself.
"""
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=4000
    )

    result = response.choices[0].message.content

    if not result:
        raise RuntimeError("Groq returned an empty response.")

    return result
