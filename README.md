# windows-desktop-control

Windows desktop chat and UI automation skill for OpenClaw.

This repository currently contains the `windows-desktop-control` skill folder, focused on:
- controlling Windows desktop applications
- activating windows reliably
- clicking and typing in desktop apps
- OCR-assisted verification
- WeChat chat automation as the first working adapter

## Current status

This project is **usable now**, but still in active iteration.

### Already working
- window enumeration
- window activation
- mouse / keyboard control
- screenshot capture
- OCR setup with Tesseract + pytesseract
- OCR region crop + preprocessing
- WeChat `文件传输助手` popup-window send flow
- first version of generic chat-send interface for WeChat

### Implemented interfaces
Inside `windows-desktop-control/scripts/desktop_action.py`:
- `send_to_chat_by_name(app, chat_name, text)`
- `send_to_current_chat(app, text)`

Current adapter support:
- `wechat`

### Current WeChat capability
The current WeChat adapter can already:
- detect WeChat popup chat windows
- focus the popup chat window
- click the input area
- paste Chinese text through clipboard
- send with Enter

This path has been smoke-tested successfully with `文件传输助手`.

## Repository layout

```text
windows-desktop-control/
├── SKILL.md
├── references/
│   ├── strategy.md
│   ├── target-app-notes.md
│   ├── troubleshooting.md
│   └── verification.md
└── scripts/
    ├── desktop_action.py
    ├── input_control.ps1
    ├── screenshot.ps1
    ├── test_desktop_action.py
    ├── test_ui_probe.py
    ├── test_verify_state.py
    ├── test_wechat_adapter.py
    ├── ui_probe.py
    ├── verify_state.py
    ├── vision_find.py
    ├── wechat_adapter.py
    └── window_control.ps1
```

## What this skill is for

Use this skill when you want OpenClaw to automate Windows desktop apps such as:
- WeChat
- QQ
- Feishu desktop client
- Explorer
- Notepad
- Settings
- other Windows GUI apps

Especially suitable for tasks like:
- switch to a target app
- search and open a chat
- send text into a chat window
- verify success with screenshot or OCR

## How it works

The skill uses a layered approach:

1. **window control**
   - activate the correct app/window first
2. **desktop input**
   - mouse and keyboard actions
3. **UI probing**
   - enumerate windows and locate targets
4. **OCR verification**
   - verify target text appears where expected
5. **adapter routing**
   - platform-specific logic such as WeChat popup-window sending

## Current usage

### 1. Open WeChat file helper flow

```bash
python windows-desktop-control/scripts/desktop_action.py open-wechat-file-transfer
```

This flow:
- activates WeChat
- searches for `文件传输助手`
- screenshots the result
- verifies expected text with OCR

### 2. Send to a named WeChat chat

```bash
python windows-desktop-control/scripts/desktop_action.py send-to-chat-by-name --app wechat --chat-name 文件传输助手 --text "你好"
```

### 3. Send to the current WeChat chat

```bash
python windows-desktop-control/scripts/desktop_action.py send-to-current-chat --app wechat --text "你好"
```

## Testing

Run all tests:

```bash
python -m unittest discover -s windows-desktop-control/scripts -p "test_*.py" -v
```

At the time of upload, the local test suite passes.

## Requirements

Current environment assumptions:
- Windows
- Python 3.x
- PowerShell
- Tesseract OCR installed
- `pytesseract`
- `pywinauto`

## Limitations

Current limitations are important:
- WeChat automation still depends on desktop layout behavior and popup-window behavior
- non-WeChat adapters are not implemented yet
- QQ / Feishu / browser chat support are planned, not complete
- some desktop apps expose poor UI metadata, so OCR and fallback clicking are still necessary

## Planned next steps

- strengthen WeChat adapter stability
- finish generic current-chat send flow
- add QQ adapter
- add Feishu desktop adapter
- add browser-chat adapter path for web apps
- improve post-send verification

## For OpenClaw users

This repository currently stores the skill folder directly.

If you want to use it inside OpenClaw, place or sync the `windows-desktop-control/` folder into your skills directory and trigger it from desktop automation tasks.

## Summary

This is a practical, actively evolving Windows desktop automation skill with a working WeChat adapter and a foundation for broader chat automation across desktop and web platforms.
