# Troubleshooting

## Common failures

### Keys go to the wrong app
Cause: target window was not truly foreground.
Fix: re-activate target window and verify foreground title before typing.

### Click lands on the wrong UI area
Cause: coordinate drift, scaling, layout change, or app was not ready.
Fix: re-probe UI elements or use OCR before retrying.

### UIAutomation returns little or no useful metadata
Cause: Qt, Electron, or custom-drawn app.
Fix: switch to screenshot + OCR or image matching fallback.

### App is stuck on loading screen
Cause: app state issue, not control failure.
Fix: wait, refresh, or restart the app before continuing.
