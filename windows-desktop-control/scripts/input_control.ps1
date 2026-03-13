param(
  [string]$Action,
  [int]$X = 0,
  [int]$Y = 0,
  [string]$Text,
  [string]$Key
)

Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class MouseOps {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, UIntPtr dwExtraInfo);
}
"@

function Invoke-Click {
  [MouseOps]::mouse_event(0x0002,0,0,0,[UIntPtr]::Zero)
  Start-Sleep -Milliseconds 50
  [MouseOps]::mouse_event(0x0004,0,0,0,[UIntPtr]::Zero)
}

switch ($Action) {
  'move' { [MouseOps]::SetCursorPos($X, $Y) | Out-Null }
  'click' { Invoke-Click }
  'doubleclick' { Invoke-Click; Start-Sleep -Milliseconds 80; Invoke-Click }
  'type' { [System.Windows.Forms.SendKeys]::SendWait($Text) }
  'press' { [System.Windows.Forms.SendKeys]::SendWait($Key) }
  default { throw "Unsupported Action: $Action" }
}
