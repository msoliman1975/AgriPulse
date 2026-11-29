# Demo video pipeline (Arabic UI, Arabic voice-over)

Produces one 1080p clip per storyboard: branded intro card, the real app
recorded in Arabic, Arabic narration, Arabic captions burned in plus an
`.ar.srt`, and an outro card.

House style for every clip (owner's decisions, 2026-11-29):

- Scripts in Modern Standard Arabic (فصحى), professional tone. No Egyptian
  colloquial wording. Use the app's own terms (القطع, not بلوك).
- Voice `ar-EG-ShakirNeural` at +8%, shared with the slide-deck voice-over.
- The brand is said in English, "Agri-Puhls" (Agri as in agriculture, Pulse
  like a heart pulse). `tts.py` swaps it into the spoken text only; captions
  keep the written name.

```bash
bash scripts/demo-video/setup.sh                 # once per session: TTS client + fonts
scripts/demo-video/run.sh scripts/demo-video/storyboards/01-overview.json
```

Output goes to `out/demo-video/<clip>/` (gitignored). Login comes from the
environment only: `AGRIPULSE_DEMO_USER` / `AGRIPULSE_DEMO_PASSWORD` (a demo
tenant admin). Network: `app.`, `api.`, `keycloak.agripulse.cloud` and
`speech.platform.bing.com`.

How alignment works: `tts.py` voices each scene first and keeps per-word
timings. `record.cjs` keeps every scene on screen exactly as long as its
narration, runs each action at its `at` fraction of the scene, and pauses
capture while pages load. `compose.py` places each scene's audio at the
scene's recorded start and times captions word by word.

Storyboard actions: `goto` (path, `{farm}` substituted; `pre: true` runs it
before the narration), `click`, `hover`, `spot` / `unspot` (highlight box),
`scroll`, `move`, `wait`. Targets: `{"role","name"}`, `{"text"}` or `{"css"}`.
`optional: true` lets the recording continue when a target is missing.

Recordings are read-only: never Save, Apply, Publish or Delete in a storyboard.
