# claude-edit-studio

Two Claude Code skills for "30 Days of Claude", day 10:

- `skills/edit-stili-olusturucu`: asks the viewer about their editing style one question at a time, studies
  2-4 reference videos, writes a personal edit skill (default `benim-edit-stilim`) and edits their video.
- `skills/mini-editor`: local page to play a version, click the timeline and leave like/dislike notes,
  saved to `vN.feedback.json` for Claude.

The builder skill carries its editorial knowledge in `references/` (interview, reference analysis, editing
principles, feedback dictionary, quality check). The generated personal skill gets its own copy.
`edit.py kontrol` runs automatic checks on a version before it is shown.

Stack: Python standard library, ffmpeg (burned-in ASS captions) and faster-whisper. Everything runs locally.

## Showcase

The mini editor: play a version, click the timeline, leave a like or dislike note, send it to Claude.

![Mini editor](docs/mini-editor.png)

Result of one full run (10 second raw clip, edited by the generated personal skill, after feedback round): [docs/demo-edited.mp4](docs/demo-edited.mp4)

## Install

Give viewers `KURULUM.md`. Manual install: copy both folders in `skills/` to `~/.claude/skills/`, then run
`python ~/.claude/skills/edit-stili-olusturucu/scripts/kurulum.py`.

## Develop

```
python tests/run_tests.py     # engine, editor server and skill generation
python tools/paketle.py       # builds dist/claude-edit-studio.zip
```

`tests/chat_turn.ps1` drives a headless Claude Code session as a viewer (manual end-to-end test).
Set `EDIT_ARACLARI_DIR` to keep the virtual environment inside the project while testing.

## Limits

- Tested on Windows 11 only. macOS paths are handled in code but have not been run on a Mac.
- No motion graphics, face tracking or background removal.
- Instagram and TikTok reference links often need a login; viewers can pass downloaded files instead.
- The transcript uses the Whisper `small` model; Claude is told to proofread it before rendering.
