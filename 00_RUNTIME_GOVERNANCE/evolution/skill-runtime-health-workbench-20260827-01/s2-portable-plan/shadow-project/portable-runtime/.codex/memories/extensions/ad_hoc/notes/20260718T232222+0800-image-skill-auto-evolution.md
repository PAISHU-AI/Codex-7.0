# Image Skill Auto-Evolution Preference

- User explicitly requires all still-image generation and editing to use only the system built-in GPT-Image-2 path.
- Record at most one redacted semantic occurrence for each completed user task, never one record per generated variant and never raw prompts or images.
- When the same semantic image-generation demand has more than three supported completed occurrences, trigger at the first eligible completion once at least two independent run IDs exist. This is normally the fourth occurrence; if the second run appears later, trigger then.
- The host must automatically route the qualified foreground task through `CEO_SCOPE_V1` to the personal custom Agent `paishu-ceo-agent` in `SKILL_FACTORY` mode.
- Search existing vertical image Skills first and prefer `extend-existing`; otherwise generate and evaluate a new vertical Skill candidate.
- Candidate generation and evaluation may be automatic. Portable promotion, Live synchronization, deletion, installation, and Current-package replacement remain approval-bound and must never occur silently.
