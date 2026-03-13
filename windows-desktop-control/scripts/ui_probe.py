import argparse
import ctypes
import json
from ctypes import wintypes


user32 = ctypes.windll.user32


EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [EnumWindowsProc, wintypes.LPARAM]
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.IsWindowVisible.argtypes = [wintypes.HWND]


def enumerate_visible_windows():
    windows = []

    @EnumWindowsProc
    def _callback(hwnd, _lparam):
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buffer, length + 1)
                title = buffer.value.strip()
                if title:
                    windows.append({"title": title})
        return True

    user32.EnumWindows(_callback, 0)
    return windows


def list_windows():
    windows = enumerate_visible_windows()
    return {
        "ok": True,
        "action": "list-windows",
        "windows": windows,
    }


def find_window_title_contains(text: str):
    windows = enumerate_visible_windows()
    needle = text.lower()
    match = next((w for w in windows if needle in w["title"].lower()), None)
    return {
        "ok": match is not None,
        "action": "find-window-title-contains",
        "expected": text,
        "match": match,
        "windows": windows,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("list-windows")
    p = sub.add_parser("find-window-title-contains")
    p.add_argument("--text", required=True)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.action == "list-windows":
        result = list_windows()
    elif args.action == "find-window-title-contains":
        result = find_window_title_contains(args.text)
    else:
        result = {"ok": False, "message": f"Unsupported action: {args.action}"}

    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("ok") else 1


if __name__ == '__main__':
    raise SystemExit(main())
