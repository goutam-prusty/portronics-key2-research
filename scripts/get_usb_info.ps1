<#
.SYNOPSIS
    Collects detailed USB PnP information for the Portronics Key2 (25A7:FA67) receiver.
.DESCRIPTION
    Uses built-in Windows PowerShell CIM/WMI cmdlets to dump hardware IDs, compatible IDs,
    bus-reported descriptions, and child HID collections without installing third-party dependencies.
#>

[CmdletBinding()]
param(
    [string]$TargetVID = "25A7",
    [string]$TargetPID = "FA67",
    [string]$OutputFile = ""
)

if ([string]::IsNullOrWhiteSpace($OutputFile)) {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    if ([string]::IsNullOrWhiteSpace($scriptDir)) { $scriptDir = (Get-Location).Path }
    $OutputFile = Join-Path (Split-Path -Parent $scriptDir) "captures\usb\usb_pnp_dump.json"
}

Write-Host "[-] Searching for USB devices matching VID_$TargetVID & PID_$TargetPID..." -ForegroundColor Cyan

$usbDevices = Get-PnpDevice | Where-Object { $_.InstanceId -like "*VID_$TargetVID&PID_$TargetPID*" }

if (-not $usbDevices) {
    Write-Warning "No devices found matching VID $TargetVID and PID $TargetPID."
    Write-Host "Listing all connected USB input devices instead for verification..." -ForegroundColor Yellow
    Get-PnpDevice -Class "HIDClass", "Keyboard", "Mouse", "USB" | 
        Select-Object Status, Class, FriendlyName, InstanceId | Format-Table -AutoSize
    exit 1
}

Write-Host "[+] Found $($usbDevices.Count) related device instances." -ForegroundColor Green

$results = [System.Collections.Generic.List[PSObject]]::new()

foreach ($dev in $usbDevices) {
    Write-Host "  -> Processing: $($dev.FriendlyName) [$($dev.InstanceId)]" -ForegroundColor Gray
    
    $props = Get-PnpDeviceProperty -InstanceId $dev.InstanceId -ErrorAction SilentlyContinue | 
        Where-Object { $_.Data -ne $null } |
        Select-Object KeyName, Type, Data
    
    $devObj = [PSCustomObject]@{
        Status       = $dev.Status
        Class        = $dev.Class
        FriendlyName = $dev.FriendlyName
        InstanceId   = $dev.InstanceId
        Properties   = $props
    }
    
    $results.Add($devObj)
}

$outputDir = Split-Path -Parent $OutputFile
if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
}

$results | ConvertTo-Json -Depth 5 | Set-Content -Path $OutputFile -Encoding UTF8
Write-Host "[+] Detailed dump written to: $OutputFile" -ForegroundColor Green
