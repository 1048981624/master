import json
import sys


def main():
    # Placeholder for OCR / image-based targeting.
    # Expected future actions: find_text, match_template, locate_region.
    result = {
        'ok': False,
        'message': 'vision_find.py is a scaffold placeholder. Implement OCR / visual targeting here.',
        'args': sys.argv[1:],
    }
    print(json.dumps(result, ensure_ascii=False))
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
