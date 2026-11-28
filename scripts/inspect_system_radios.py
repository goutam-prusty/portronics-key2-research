import subprocess
import json
import os
import sys

def run_ps(cmd):
    try:
        res = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=30)
        return res.stdout.strip(), res.stderr.strip()
    except Exception as e:
        return "", str(e)

def main():
    results = {}
    
    # 1. Computer System & OS
    out, _ = run_ps("Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer, Model, SystemType | ConvertTo-Json")
    try:
        results["ComputerSystem"] = json.loads(out)
    except:
        results["ComputerSystem"] = out

    out, _ = run_ps("Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture | ConvertTo-Json")
    try:
        results["OperatingSystem"] = json.loads(out)
    except:
        results["OperatingSystem"] = out

    # 2. Network Adapters
    out, _ = run_ps("Get-NetAdapter | Select-Object Name, InterfaceDescription, Status, MacAddress, LinkSpeed, DriverInformation | ConvertTo-Json")
    try:
        results["NetAdapters"] = json.loads(out)
    except:
        results["NetAdapters"] = out

    # 3. WLAN Driver & Capabilities
    out, _ = run_ps("netsh wlan show drivers")
    results["WLAN_Drivers"] = out

    out, _ = run_ps("netsh wlan show wirelesscapabilities")
    results["WLAN_Capabilities"] = out

    out, _ = run_ps("netsh wlan show interfaces")
    results["WLAN_Interfaces"] = out

    # 4. Bluetooth Adapters & PnP Details
    out, _ = run_ps("Get-PnpDevice -Class Bluetooth | Select-Object FriendlyName, InstanceId, Status, Class, Problem | ConvertTo-Json")
    try:
        results["Bluetooth_PnpDevices"] = json.loads(out)
    except:
        results["Bluetooth_PnpDevices"] = out

    # Driver details for Realtek Bluetooth and Wi-Fi
    out, _ = run_ps("Get-CimInstance Win32_PnPSignedDriver | Where-Object { $_.DeviceName -like '*RTL8852AE*' -or $_.DeviceName -like '*Realtek*Bluetooth*' } | Select-Object DeviceName, DriverVersion, DriverDate, Manufacturer, InfName | ConvertTo-Json")
    try:
        results["Radio_Drivers"] = json.loads(out)
    except:
        results["Radio_Drivers"] = out

    # 5. Connected / paired Bluetooth Details (specifically Toad One and Key11)
    out, _ = run_ps("Get-PnpDevice | Where-Object { $_.InstanceId -like '*DEV_VID&0225A7*' -or $_.FriendlyName -like '*Toad*' -or $_.FriendlyName -like '*Key11*' } | Select-Object FriendlyName, InstanceId, Status, Present | ConvertTo-Json")
    try:
        results["Target_BT_Devices"] = json.loads(out)
    except:
        results["Target_BT_Devices"] = out

    # 6. Android ADB check
    out, _ = run_ps("adb devices -l")
    results["ADB_Devices"] = out

    # Also check USB PnP for Android devices
    out, _ = run_ps("Get-PnpDevice -PresentOnly | Where-Object { $_.Class -in @('AndroidUsbDeviceClass', 'WPD', 'USB') -and ($_.FriendlyName -like '*Android*' -or $_.FriendlyName -like '*Phone*' -or $_.FriendlyName -like '*Galaxy*' -or $_.FriendlyName -like '*Redmi*' -or $_.FriendlyName -like '*Xiaomi*' -or $_.FriendlyName -like '*Pixel*' -or $_.FriendlyName -like '*OnePlus*') } | Select-Object FriendlyName, InstanceId, Class | ConvertTo-Json")
    try:
        results["USB_Android_Candidates"] = json.loads(out)
    except:
        results["USB_Android_Candidates"] = out

    os.makedirs("captures/system", exist_ok=True)
    with open("captures/system/radio_inventory.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("Radio inventory complete. Written to captures/system/radio_inventory.json")

if __name__ == "__main__":
    main()
