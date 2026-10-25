# Provider-neutral handoff

This Skill does not select or invoke tools. Create this envelope only after the user explicitly chooses a production environment and confirms rights, cost, and execution scope.

```yaml
production_status: production-package-ready
master_spec:
  aspect_ratio: "21:9"
  resolution: "1080p"
  on_screen_text: forbidden
  voiceover_language: English
inputs:
  approved_facts: []
  rights_cleared_assets: []
  prohibited_claims: []
keyframes:
  briefs: []
motion_clips:
  briefs: []
voiceover:
  script: ""
  timing_ledger: []
music:
  behavior_brief: ""
edit:
  cut_and_mix_score: []
adapter_requirements:
  supports_21_9: true
  preserves_zero_text: true
  accepts_start_frame_only_when_needed: true
  provider_selected_by_user: true
  account_or_voice_ids_embedded: false
```

Reject any adapter that cannot preserve 21:9 or zero on-screen text. Keep provider selection, authentication, account data, voice IDs, media generation, upload, editing, export, and publication outside this Skill. A downstream Multimedia Owner or an explicitly selected provider adapter owns those actions.
