import argparse
import ctypes
import json
import time
from ctypes import wintypes

from pywinauto import Desktop


user32 = ctypes.windll.user32


def find_windows_by_title(text: str):
    windows = []
    for win in Desktop(backend='uia').windows():
        try:
            title = win.window_text()
            if title and text.lower() in title.lower():
                windows.append({'handle': win.handle, 'title': title})
        except Exception:
            continue
    return windows


def get_foreground_window():
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return {'handle': None, 'title': ''}
    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return {'handle': hwnd, 'title': buffer.value}


def send_text_to_window(handle: int, text: str) -> dict:
    try:
        win = Desktop(backend='uia').window(handle=handle)
        win.set_focus()
        time.sleep(0.2)
        # known-good path from prior successful run
        win.click_input(coords=(250, 560))
        time.sleep(0.2)
        user32.OpenClipboard(0)
        user32.CloseClipboard()
    except Exception:
        pass

    # use PowerShell clipboard+SendKeys path for Chinese text reliability
    import subprocess, sys
    ps = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        f"Set-Clipboard -Value '{text.replace("'", "''")}'; "
        "Start-Sleep -Milliseconds 250; "
        "[System.Windows.Forms.SendKeys]::SendWait('^v'); "
        "Start-Sleep -Milliseconds 200; "
        "[System.Windows.Forms.SendKeys]::SendWait('{ENTER}')"
    )
    completed = subprocess.run(['powershell', '-Command', ps], capture_output=True, text=True, check=False)
    return {
        'ok': completed.returncode == 0,
        'adapter': 'wechat',
        'handle': handle,
        'text': text,
        'returncode': completed.returncode,
        'stderr': (completed.stderr or '').strip(),
    }


def send_by_name(chat_name: str, text: str) -> dict:
    matches = find_windows_by_title(chat_name)
    if not matches:
        return {
            'ok': False,
            'adapter': 'wechat',
            'action': 'send-by-name',
            'reason': 'chat-window-not-found',
            'chat_name': chat_name,
            'text': text,
        }
    result = send_text_to_window(matches[0]['handle'], text)
    result.update({'action': 'send-by-name', 'chat_name': chat_name, 'match': matches[0]})
    return result


def send_current(text: str) -> dict:
    fg = get_foreground_window()
    title = fg.get('title', '')
    if not any(k in title for k in ['微信', '文件传输助手']):
        return {
            'ok': False,
            'adapter': 'wechat',
            'action': 'send-current',
            'reason': 'foreground-not-wechat',
            'foreground': fg,
            'text': text,
        }
    result = send_text_to_window(fg['handle'], text)
    result.update({'action': 'send-current', 'foreground': fg})
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='action', required=True)

    p1 = sub.add_parser('send-by-name')
    p1.add_argument('--chat-name', required=True)
    p1.add_argument('--text', required=True)

    p2 = sub.add_parser('send-current')
    p2.add_argument('--text', required=True)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.action == 'send-by-name':
        result = send_by_name(args.chat_name, args.text)
    elif args.action == 'send-current':
        result = send_current(args.text)
    else:
        result = {'ok': False, 'message': f'Unsupported action: {args.action}'}

    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get('ok') else 1


if __name__ == '__main__':
    raise SystemExit(main())
