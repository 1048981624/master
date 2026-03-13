---
name: windows-desktop-control
description: Control Windows desktop applications through window activation, keyboard input, mouse actions, UIAutomation probing, OCR-assisted visual targeting, and post-action verification. Use when operating native desktop apps like WeChat, QQ, Explorer, Notepad, Settings, or any Windows GUI that requires clicking, typing, switching windows, locating UI elements, or validating desktop state after actions.
---

# Windows Desktop Control

Use this skill for Windows GUI automation tasks.

## Core workflow

1. Confirm the target app/window exists before sending any input.
2. Activate the correct window before keyboard or mouse actions.
3. Prefer element-based control through `scripts/ui_probe.py`.
4. If element lookup fails, fall back to OCR/visual targeting through `scripts/vision_find.py`.
5. Use raw coordinate clicks only as the last resort.
6. After each critical action, validate state through screenshot, OCR, or foreground-window checks.
7. If validation fails, retry once with a different targeting strategy before reporting failure.

## Execution priority

1. Window activation
2. UI element targeting
3. OCR / visual targeting
4. Raw coordinate click

## Scripts

- `scripts/window_control.ps1`: list, activate, wait for, and inspect windows
- `scripts/input_control.ps1`: mouse and keyboard actions
- `scripts/screenshot.ps1`: capture desktop state
- `scripts/ui_probe.py`: UIAutomation / pywinauto probing
- `scripts/vision_find.py`: OCR and image-based targeting
- `scripts/verify_state.py`: post-action validation
- `scripts/desktop_action.py`: orchestrated workflows

## References

Read these files when needed:

- `references/strategy.md`: fallback strategy and control selection
- `references/verification.md`: what counts as success after a desktop action
- `references/troubleshooting.md`: common failure modes and recovery steps
- `references/target-app-notes.md`: app-specific notes such as WeChat quirks

## Minimum operating rules

- Never assume a click succeeded without verification.
- Never send keys unless the intended window is confirmed foreground.
- Prefer deterministic scripts over ad-hoc shell one-liners when repeating workflows.
- Save screenshots for important transitions so failures can be diagnosed.
- When an app exposes poor UIAutomation metadata, switch to OCR or image fallback instead of repeatedly guessing coordinates.
