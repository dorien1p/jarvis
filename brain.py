import subprocess

MODEL = "tinyllama"

SYSTEM_PROMPT = """
You are Jarvis, a concise AI assistant.
- Respond clearly and briefly
- Do not make up scenarios
- Do not roleplay
- Answer the question directly
- Keep responses under 2 sentences
"""

def ask_jarvis(prompt: str) -> str:
    full_prompt = SYSTEM_PROMPT + "\nUser: " + prompt + "\nJarvis:"

    result = subprocess.run(
        ["ollama", "run", MODEL, full_prompt],
        capture_output=True,
        text=True
    )

    return result.stdout.strip()
