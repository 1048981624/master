import argparse
import ctypes
import importlib.util
import json
import sys
from pathlib import Path


user32 = ctypes.windll.user32


def get_foreground_window_title() -> str:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return ""
    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value


def foreground_title_contains(expected: str) -> dict:
    actual = get_foreground_window_title()
    ok = expected.lower() in actual.lower()
    return {
        "ok": ok,
        "check": "foreground-title-contains",
        "expected": expected,
        "actual": actual,
    }


def file_exists(path: str) -> dict:
    actual = Path(path).exists()
    return {
        "ok": actual,
        "check": "file-exists",
        "expected": path,
        "actual": actual,
    }


def get_tesseract_cmd() -> str:
    candidates = [
        Path('C:/Program Files/Tesseract-OCR/tesseract.exe'),
        Path('C:/Users/Administrator/AppData/Local/Programs/Tesseract-OCR/tesseract.exe'),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate.as_posix()
    return 'tesseract'


def parse_region(region: str | None):
    if not region:
        return None
    parts = [int(x.strip()) for x in region.split(',') if x.strip()]
    if len(parts) != 4:
        raise ValueError('region must be x,y,width,height')
    return tuple(parts)


def extract_text_from_image(path: str, region: str | None = None) -> dict:
    image_path = Path(path)
    if not image_path.exists():
        return {"ok": False, "message": f"Image not found: {path}"}

    has_pytesseract = importlib.util.find_spec('pytesseract') is not None
    has_pil = importlib.util.find_spec('PIL') is not None
    if not (has_pytesseract and has_pil):
        return {
            "ok": False,
            "message": "OCR backend unavailable",
            "backend": "none",
        }

    import pytesseract
    from PIL import Image, ImageOps

    pytesseract.pytesseract.tesseract_cmd = get_tesseract_cmd()

    image = Image.open(image_path)
    parsed_region = parse_region(region)
    if parsed_region:
        x, y, width, height = parsed_region
        image = image.crop((x, y, x + width, y + height))

    image = ImageOps.grayscale(image)
    image = image.resize((image.width * 2, image.height * 2))
    image = image.point(lambda p: 255 if p > 160 else 0)

    text = pytesseract.image_to_string(image, lang='chi_sim+eng', config='--psm 6')
    return {
        "ok": True,
        "backend": "pytesseract",
        "text": text,
        "tesseract_cmd": pytesseract.pytesseract.tesseract_cmd,
        "region": parsed_region,
    }


def image_text_contains(path: str, expected: str, region: str | None = None) -> dict:
    extracted = extract_text_from_image(path, region=region)
    if not extracted.get("ok"):
        return {
            "ok": False,
            "check": "image-text-contains",
            "expected": expected,
            "path": path,
            "reason": "ocr-failed",
            "details": extracted,
        }

    text = extracted.get("text", "")
    ok = expected.lower() in text.lower()
    return {
        "ok": ok,
        "check": "image-text-contains",
        "expected": expected,
        "path": path,
        "text": text,
        "backend": extracted.get("backend"),
        "region": extracted.get("region"),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)

    p1 = sub.add_parser("foreground-title-contains")
    p1.add_argument("--expected", required=True)

    p2 = sub.add_parser("file-exists")
    p2.add_argument("--path", required=True)

    p3 = sub.add_parser("image-text-contains")
    p3.add_argument("--path", required=True)
    p3.add_argument("--expected", required=True)
    p3.add_argument("--region")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.action == "foreground-title-contains":
        result = foreground_title_contains(args.expected)
    elif args.action == "file-exists":
        result = file_exists(args.path)
    elif args.action == "image-text-contains":
        result = image_text_contains(args.path, args.expected, region=args.region)
    else:
        result = {"ok": False, "message": f"Unsupported action: {args.action}"}

    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("ok") else 1


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    raise SystemExit(main())
