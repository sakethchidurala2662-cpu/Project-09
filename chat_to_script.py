#!/usr/bin/env python3
"""Turn a pasted chat transcript into an executable Python script."""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path


MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}/generateContent"
OUTPUT = Path(os.environ.get("CHAT_SCRIPT_OUTPUT", "generated_scripts"))

SYSTEM = """You turn chat transcripts into safe, standalone Python 3 scripts.

Rules:
- Return only Python source code, without Markdown fences or explanation.
- Use the standard library unless a transcript explicitly requires another package.
- Do not execute shell commands, access credentials, send network requests, or read
  files outside the script's working directory unless the chat explicitly asks.
- Make reasonable assumptions and include brief usage comments when needed.
- If the transcript is not enough to produce a script, make a small interactive
  script that asks for the missing information at runtime.
"""


def read_pasted_chat(ask=input):
    print("Paste the chat, then enter an empty line and type END on the next line.")
    lines = []
    while True:
        try:
            line = ask()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip().upper() == "END":
            break
        if not line and lines and lines[-1] == "":
            break
        lines.append(line)
    return "\n".join(lines).strip()


def generate_source(chat, model=None):
    if model is None:
        model = call_gemini
    return model(chat)


def call_gemini(chat):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Set GEMINI_API_KEY first (see README).")
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": [{"role": "user", "parts": [{"text": chat}]}],
        "generationConfig": {"temperature": 0.2},
    }
    request = urllib.request.Request(
        URL.format(MODEL),
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            reply = json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"Gemini error {exc.code}: {exc.read().decode(errors='replace')[:400]}"
        )
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"Network error: {exc}")
    try:
        parts = reply["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        raise RuntimeError(f"No answer from the model: {json.dumps(reply)[:400]}")
    return "".join(part.get("text", "") for part in parts)


def clean_source(source):
    source = source.strip()
    match = re.fullmatch(r"```(?:python)?\s*(.*?)\s*```", source, re.DOTALL | re.IGNORECASE)
    if match:
        source = match.group(1).strip()
    return source


def save_source(source, output=None, stamp=None):
    output = output or OUTPUT
    stamp = stamp or datetime.now().strftime("%Y%m%d-%H%M%S")
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"chat-script-{stamp}.py"
    counter = 2
    while path.exists():
        path = output / f"chat-script-{stamp}-{counter}.py"
        counter += 1
    path.write_text(source.rstrip() + "\n", encoding="utf-8")
    path.chmod(0o755)
    return path


def main():
    chat = read_pasted_chat()
    if not chat:
        print("No chat pasted.", file=sys.stderr)
        return 2
    try:
        source = clean_source(generate_source(chat))
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    if not source:
        print("The model did not produce a script.", file=sys.stderr)
        return 1

    print("\n--- generated script ---")
    print(source)
    if input("\nSave this script? [y/N] ").strip().lower() != "y":
        print("Not saved.")
        return 0
    path = save_source(source)
    print(f"Saved: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
