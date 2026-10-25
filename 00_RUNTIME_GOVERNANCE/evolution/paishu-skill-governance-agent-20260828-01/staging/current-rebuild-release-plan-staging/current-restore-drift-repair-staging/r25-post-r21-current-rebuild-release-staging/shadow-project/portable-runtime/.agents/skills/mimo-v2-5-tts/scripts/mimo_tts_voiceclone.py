#!/usr/bin/env python3
"""MiMo V2.5 TTS consent-gated voice-clone client."""

import argparse
import base64
import os
from pathlib import Path

def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    parser.add_argument("--voice-file", required=True)
    parser.add_argument("--context", default="")
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--rights-confirmed",
        action="store_true",
        help="Confirm the user owns this voice or has the speaker's informed permission",
    )
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def encoded_voice(value: str) -> str:
    path = Path(value).expanduser()
    if not path.is_file():
        raise SystemExit(f"Voice file not found: {path}")
    mime = {".mp3": "audio/mpeg", ".wav": "audio/wav"}.get(path.suffix.lower())
    if not mime:
        raise SystemExit("Voice sample must be MP3 or WAV")
    raw = path.read_bytes()
    if len(raw) > 10 * 1024 * 1024:
        raise SystemExit("Voice sample exceeds 10 MB")
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def main() -> None:
    args = arguments()
    if not args.rights_confirmed:
        raise SystemExit("Voice cloning blocked: obtain informed rights confirmation, then pass --rights-confirmed")
    output = Path(args.output).expanduser()
    if output.exists() and not args.force:
        raise SystemExit(f"Refusing to overwrite existing output: {output}; pass --force after approval")
    key = os.environ.get("MIMO_API_KEY")
    if not key:
        raise SystemExit("MIMO_API_KEY is not set")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("Python package 'openai' is not installed") from exc
    messages = []
    if args.context:
        messages.append({"role": "user", "content": args.context})
    messages.append({"role": "assistant", "content": args.text})
    response = OpenAI(api_key=key, base_url="https://api.xiaomimimo.com/v1").chat.completions.create(
        model="mimo-v2.5-tts-voiceclone",
        messages=messages,
        audio={"format": "wav", "voice": encoded_voice(args.voice_file)},
    )
    audio = response.choices[0].message.audio
    data = getattr(audio, "data", None) if audio is not None else None
    if not data:
        raise SystemExit("No audio data returned")
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        output.write_bytes(base64.b64decode(data, validate=True))
    except Exception:
        if output.exists():
            output.unlink()
        raise
    print(output)


if __name__ == "__main__":
    main()
