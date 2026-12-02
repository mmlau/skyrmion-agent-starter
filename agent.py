import json
import os
from pathlib import Path
from datetime import datetime
from openai import OpenAI
from tools import TOOLS, TOOL_SCHEMAS

MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b-instruct")
BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("OLLAMA_API_KEY", "ollama")
MAXITER = 20
SESSIONS_DIR = Path("sessions")

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    timeout=60.0,
)

SYSTEM_PROMPT = """You are a local assistant for inspecting simulation data, analyzing skyrmions, and plotting results.
Use the provided tools when needed and answer concisely. If you are unsure what tool to use, ask the user.
Tell the user only facts you can extract from the data. Do not make up facts yourself.
If you don't know something, tell the user what you don't know.
When inspecting runs, use `list_runs` to see available runs and their parameters; cached DataLoaders are reused automatically across tool calls."""

def create_session_log() -> Path:
    """Create a new Markdown log file for the current interactive session."""
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_path = SESSIONS_DIR / f"session_{timestamp}.md"
    header = (
        f"# Agent Session ({timestamp})\n\n"
        f"- **Model:** `{MODEL}`\n\n"
        f"---\n\n"
    )
    log_path.write_text(header, encoding="utf-8")
    return log_path


def append_log(log_path: Path, text: str) -> None:
    with log_path.open("a", encoding="utf-8") as f:
        f.write(text)

def run_agent(messages: list, log_path: Path | None = None, max_steps: int = MAXITER) -> str:
    for _ in range(max_steps):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
            max_tokens=800,
            temperature=0.0,
        )
        msg = response.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content or ""

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            print(f"-> {name}({args})")
            if log_path is not None:
                append_log(
                    log_path,
                    f"- **Tool call:** `{name}({json.dumps(args, ensure_ascii=False)})`\n",
                )
            try:
                result = str(TOOLS[name](**args))
            except Exception as e:
                result = f"Error: {e}"
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "Step limit reached."


def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    log_path = create_session_log()
    print(f"Ready ('quit' to exit). Saving chat to {log_path}")
    try:
        while True:
            user_in = input("\nYou: ").strip()
            if user_in.lower() in ("quit", "exit"):
                break
            if not user_in:
                continue
            append_log(log_path, f"## You\n\n{user_in}\n\n### Activity\n\n")
            messages.append({"role": "user", "content": user_in})
            reply = run_agent(messages, log_path=log_path)
            print("\nAgent:", reply)
            append_log(log_path, f"\n### Agent\n\n{reply}\n\n---\n\n")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")


if __name__ == "__main__":
    main()