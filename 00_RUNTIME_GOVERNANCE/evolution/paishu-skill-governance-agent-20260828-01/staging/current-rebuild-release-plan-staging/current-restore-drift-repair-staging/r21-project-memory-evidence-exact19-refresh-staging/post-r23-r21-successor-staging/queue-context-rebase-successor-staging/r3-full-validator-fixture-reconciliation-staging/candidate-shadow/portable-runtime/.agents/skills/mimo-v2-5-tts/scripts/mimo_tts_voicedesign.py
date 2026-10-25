#!/usr/bin/env python3
"""MiMo V2.5 TTS voice-design client (adapted from XiaomiMiMo/MiMo-Skills)."""

import argparse
import base64
import os
from pathlib import Path

def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    parser.add_argument("--context", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = arguments()
    path = Path(args.output).expanduser()
    if path.exists() and not args.force:
        raise SystemExit(f"Refusing to overwrite existing output: {path}; pass --force after approval")
    key = os.environ.get("MIMO_API_KEY")
    if not key:
        raise SystemExit("MIMO_API_KEY is not set")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("Python package 'openai' is not installed") from exc
    response = OpenAI(api_key=key, base_url="https://api.xiaomimimo.com/v1").chat.completions.create(
        model="mimo-v2.5-tts-voicedesign",
        messages=[
            {"role": "user", "content": args.context},
            {"role": "assistant", "content": args.text},
        ],
        audio={"format": "wav"},
    )
    audio = response.choices[0].message.audio
    data = getattr(audio, "data", None) if audio is not None else None
    if not data:
        raise SystemExit("No audio data returned")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_bytes(base64.b64decode(data, validate=True))
    except Exception:
        if path.exists():
            path.unlink()
        raise
    print(path)


if __name__ == "__main__":
    main()
