#!/usr/bin/env python3
"""MiMo V2.5 TTS preset-voice client (adapted from XiaomiMiMo/MiMo-Skills)."""

import argparse
import base64
import os
import sys
from pathlib import Path

VOICES = ("冰糖", "茉莉", "苏打", "白桦", "Mia", "Chloe", "Milo", "Dean")


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    parser.add_argument("--voice", required=True, choices=VOICES)
    parser.add_argument("--context", default="")
    parser.add_argument("--output", required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def output_path(value: str, force: bool) -> Path:
    path = Path(value).expanduser()
    if path.exists() and not force:
        raise SystemExit(f"Refusing to overwrite existing output: {path}; pass --force after approval")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def client():
    key = os.environ.get("MIMO_API_KEY")
    if not key:
        raise SystemExit("MIMO_API_KEY is not set")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("Python package 'openai' is not installed") from exc
    return OpenAI(api_key=key, base_url="https://api.xiaomimimo.com/v1")


def main() -> None:
    args = arguments()
    messages = []
    if args.context:
        messages.append({"role": "user", "content": args.context})
    messages.append({"role": "assistant", "content": args.text})
    response = client().chat.completions.create(
        model="mimo-v2.5-tts",
        messages=messages,
        audio={"format": "wav", "voice": args.voice},
    )
    audio = response.choices[0].message.audio
    data = getattr(audio, "data", None) if audio is not None else None
    if not data:
        raise SystemExit("No audio data returned")
    path = output_path(args.output, args.force)
    try:
        path.write_bytes(base64.b64decode(data, validate=True))
    except Exception:
        if path.exists():
            path.unlink()
        raise
    print(path)


if __name__ == "__main__":
    main()
