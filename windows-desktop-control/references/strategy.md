# Strategy

## Control selection order

1. Window activation and foreground check
2. UIAutomation / element lookup
3. OCR or image-assisted targeting
4. Raw coordinate click

## Retry rule

- Retry once after a failed verification.
- Change strategy on retry. Do not repeat the exact same blind action.

## WeChat rule

For WeChat-like apps, always verify:
- window is foreground
- search result is visible
- chat title or right-pane text confirms entry into the target conversation
