# Verification

A desktop action counts as successful only if at least one verification method passes:

- Foreground window title matches expectation
- OCR finds target text in the expected region
- UIAutomation finds the expected element after the action
- Screenshot comparison shows the expected state transition
- Focus lands in the intended input box

## Bad pattern

- Click and assume success.

## Good pattern

- Click
- Capture state
- Verify title, OCR text, or UI element
- Report success only after verification
