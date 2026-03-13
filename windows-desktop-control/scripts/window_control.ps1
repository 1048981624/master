param(
  [string]$Action = 'list',
  [string]$Title,
  [int]$TimeoutMs = 5000
)

Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public class Win32Enum {
  public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
}
"@

function Get-VisibleWindows {
  $result = New-Object System.Collections.Generic.List[object]
  [Win32Enum]::EnumWindows({ param($h,$l)
    if ([Win32Enum]::IsWindowVisible($h)) {
      $sb = New-Object System.Text.StringBuilder 512
      [void][Win32Enum]::GetWindowText($h, $sb, $sb.Capacity)
      $t = $sb.ToString().Trim()
      if ($t) { $result.Add([pscustomobject]@{ title = $t }) }
    }
    return $true
  }, [IntPtr]::Zero) | Out-Null
  $result
}

switch ($Action) {
  'list' { Get-VisibleWindows | ConvertTo-Json -Depth 3 }
  'activate' {
    $wshell = New-Object -ComObject WScript.Shell
    $ok = $wshell.AppActivate($Title)
    [pscustomobject]@{ ok = $ok; title = $Title } | ConvertTo-Json -Depth 3
  }
  'wait' {
    $deadline = (Get-Date).AddMilliseconds($TimeoutMs)
    do {
      $found = Get-VisibleWindows | Where-Object { $_.title -like "*$Title*" } | Select-Object -First 1
      if ($found) {
        [pscustomobject]@{ ok = $true; found = $found.title } | ConvertTo-Json -Depth 3
        exit 0
      }
      Start-Sleep -Milliseconds 300
    } while ((Get-Date) -lt $deadline)
    [pscustomobject]@{ ok = $false; found = $null } | ConvertTo-Json -Depth 3
    exit 1
  }
  default { throw "Unsupported Action: $Action" }
}
