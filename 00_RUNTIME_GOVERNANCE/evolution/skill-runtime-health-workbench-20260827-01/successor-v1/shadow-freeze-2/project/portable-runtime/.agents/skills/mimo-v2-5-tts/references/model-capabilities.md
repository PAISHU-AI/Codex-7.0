# Model Capabilities

## Reviewed models

| Model | Use | Input |
| --- | --- | --- |
| `mimo-v2.5-tts` | Preset voice synthesis, style control, audio tags, singing | Text, optional context, preset voice |
| `mimo-v2.5-tts-voicedesign` | Create a new generic voice from a description | Text and voice/style context |
| `mimo-v2.5-tts-voiceclone` | Reproduce an authorized voice sample | Text, MP3/WAV sample up to 10 MB, optional context |

Reviewed preset voices: Chinese `冰糖`, `茉莉`, `苏打`, `白桦`; English `Mia`, `Chloe`, `Milo`, `Dean`.

Natural-language context can describe pace, tone, emotion, pauses, and vocal delivery. Parenthetical/bracket tags may describe audible behavior such as sighing, coughing, whispering, or pauses; do not insert physical actions as audio tags.

For voice design, describe age range, gender presentation when relevant, timbre, resonance, articulation, pace, and emotional baseline. Avoid real-person, celebrity, living-person, or protected-character imitation.

The scripts save WAV bytes locally and never send them onward. Long-text splitting/concatenation is not automated; if needed, plan it separately and obtain approval before installing/using FFmpeg.

