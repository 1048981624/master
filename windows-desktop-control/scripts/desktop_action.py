import argparse
import json
import subprocess
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
WINDOW_CONTROL = SCRIPT_DIR / "window_control.ps1"
INPUT_CONTROL = SCRIPT_DIR / "input_control.ps1"
SCREENSHOT = SCRIPT_DIR / "screenshot.ps1"
VERIFY_STATE = SCRIPT_DIR / "verify_state.py"
WECHAT_ADAPTER = SCRIPT_DIR / "wechat_adapter.py"


def run_command(command):
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    stdout = (completed.stdout or "").strip()
    stderr = (completed.stderr or "").strip()
    payload = None
    if stdout:
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError:
            payload = {"ok": completed.returncode == 0, "stdout": stdout}
    else:
        payload = {"ok": completed.returncode == 0}
    if stderr:
        payload["stderr"] = stderr
    payload.setdefault("ok", completed.returncode == 0)
    payload["returncode"] = completed.returncode
    return payload


def powershell_script(script_path, *args):
    return [
        "powershell",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(script_path),
        *args,
    ]


def python_script(script_path, *args):
    return [sys.executable, str(script_path), *args]


def activate_and_search(window_title: str, search_text: str) -> dict:
    steps = []
    steps.append(run_command(powershell_script(WINDOW_CONTROL, "-Action", "activate", "-Title", window_title)))
    if not steps[-1].get("ok"):
        return {"ok": False, "step": "activate", "steps": steps}

    steps.append(run_command(powershell_script(INPUT_CONTROL, "-Action", "press", "-Key", "^f")))
    if not steps[-1].get("ok"):
        return {"ok": False, "step": "open-search", "steps": steps}

    steps.append(run_command(powershell_script(INPUT_CONTROL, "-Action", "type", "-Text", search_text)))
    if not steps[-1].get("ok"):
        return {"ok": False, "step": "type-search", "steps": steps}

    return {"ok": True, "action": "activate-and-search", "window": window_title, "text": search_text, "steps": steps}


def capture_screenshot(path: str) -> dict:
    return run_command(powershell_script(SCREENSHOT, "-Out", path))


def verify_file_exists(path: str) -> dict:
    return run_command(python_script(VERIFY_STATE, "file-exists", "--path", path))


def verify_image_text_contains(path: str, expected: str, region: str | None = None) -> dict:
    args = ["image-text-contains", "--path", path, "--expected", expected]
    if region:
        args.extend(["--region", region])
    return run_command(python_script(VERIFY_STATE, *args))


def activate_and_verify(window_title: str, expected_title: str) -> dict:
    steps = []
    steps.append(run_command(powershell_script(WINDOW_CONTROL, "-Action", "activate", "-Title", window_title)))
    if not steps[-1].get("ok"):
        return {"ok": False, "step": "activate", "steps": steps}

    steps.append(run_command(python_script(VERIFY_STATE, "foreground-title-contains", "--expected", expected_title)))
    return {
        "ok": steps[-1].get("ok", False),
        "action": "activate-and-verify",
        "window": window_title,
        "expected": expected_title,
        "steps": steps,
    }


def open_wechat_file_transfer() -> dict:
    screenshot_path = 'C:/Users/Administrator/.openclaw/workspace/wechat-file-transfer-check.png'
    search_result = activate_and_search('微信', '文件传输助手')
    if not search_result.get('ok'):
        return {
            'ok': False,
            'action': 'open-wechat-file-transfer',
            'stage': 'search',
            'search': search_result,
        }

    screenshot_result = capture_screenshot(screenshot_path)
    if not screenshot_result.get('ok'):
        return {
            'ok': False,
            'action': 'open-wechat-file-transfer',
            'stage': 'screenshot',
            'search': search_result,
            'screenshot': screenshot_result,
        }

    screenshot_verify = verify_file_exists(screenshot_result.get('path', screenshot_path))
    if not screenshot_verify.get('ok'):
        return {
            'ok': False,
            'action': 'open-wechat-file-transfer',
            'stage': 'screenshot-verify',
            'search': search_result,
            'screenshot': screenshot_result,
            'screenshot_verify': screenshot_verify,
        }

    ocr_verify = verify_image_text_contains(screenshot_result.get('path', screenshot_path), '文件传输助手', '0,90,420,420')
    if not ocr_verify.get('ok'):
        return {
            'ok': False,
            'action': 'open-wechat-file-transfer',
            'stage': 'ocr-verify',
            'search': search_result,
            'screenshot': screenshot_result,
            'screenshot_verify': screenshot_verify,
            'ocr_verify': ocr_verify,
        }

    verify_result = activate_and_verify('微信', '文件传输助手')
    return {
        'ok': verify_result.get('ok', False),
        'action': 'open-wechat-file-transfer',
        'search': search_result,
        'screenshot': screenshot_result,
        'screenshot_verify': screenshot_verify,
        'ocr_verify': ocr_verify,
        'verify': verify_result,
    }


def send_to_wechat_chat_by_name(chat_name: str, text: str) -> dict:
    return run_command(python_script(WECHAT_ADAPTER, 'send-by-name', '--chat-name', chat_name, '--text', text))


def send_to_wechat_current_chat(text: str) -> dict:
    return run_command(python_script(WECHAT_ADAPTER, 'send-current', '--text', text))


def send_to_chat_by_name(app: str, chat_name: str, text: str) -> dict:
    if app == 'wechat':
        return send_to_wechat_chat_by_name(chat_name, text)
    return {
        'ok': False,
        'reason': 'unsupported-app',
        'app': app,
        'chat_name': chat_name,
        'text': text,
    }


def send_to_current_chat(app: str, text: str) -> dict:
    if app == 'wechat':
        return send_to_wechat_current_chat(text)
    return {
        'ok': False,
        'reason': 'unsupported-app',
        'app': app,
        'text': text,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)

    p1 = sub.add_parser("activate-and-search")
    p1.add_argument("--window", required=True)
    p1.add_argument("--text", required=True)

    p2 = sub.add_parser("activate-and-verify")
    p2.add_argument("--window", required=True)
    p2.add_argument("--expected", required=True)

    sub.add_parser("open-wechat-file-transfer")

    p3 = sub.add_parser("send-to-chat-by-name")
    p3.add_argument("--app", required=True)
    p3.add_argument("--chat-name", required=True)
    p3.add_argument("--text", required=True)

    p4 = sub.add_parser("send-to-current-chat")
    p4.add_argument("--app", required=True)
    p4.add_argument("--text", required=True)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.action == "activate-and-search":
        result = activate_and_search(args.window, args.text)
    elif args.action == "activate-and-verify":
        result = activate_and_verify(args.window, args.expected)
    elif args.action == "open-wechat-file-transfer":
        result = open_wechat_file_transfer()
    elif args.action == "send-to-chat-by-name":
        result = send_to_chat_by_name(args.app, args.chat_name, args.text)
    elif args.action == "send-to-current-chat":
        result = send_to_current_chat(args.app, args.text)
    else:
        result = {"ok": False, "message": f"Unsupported action: {args.action}"}

    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("ok") else 1


if __name__ == '__main__':
    raise SystemExit(main())
