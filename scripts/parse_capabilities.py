import json

def main():
    with open('captures/usb/hid_capabilities_extracted.json', encoding='utf-8') as f:
        data = json.load(f)
    
    for i, c in enumerate(data):
        caps = c['Caps']
        print(f"\n=======================================================")
        print(f"Collection {i+1}: UsagePage={caps['UsagePage']}, Usage={caps['Usage']}")
        print(f"DevicePath: {c['DevicePath']}")
        print(f"Report Lengths: Input={caps['InputReportByteLength']}, Output={caps['OutputReportByteLength']}, Feature={caps['FeatureReportByteLength']}")
        
        if c.get('InputButtonCaps'):
            print("  --- Input Buttons ---")
            for b in c['InputButtonCaps']:
                print(f"    ReportID={b['ReportID']}, UsagePage={b['UsagePage']}, BitField={b['BitField']}, Range={b.get('Range') or b.get('NotRange')}")
                
        if c.get('InputValueCaps'):
            print("  --- Input Values ---")
            for v in c['InputValueCaps']:
                print(f"    ReportID={v['ReportID']}, UsagePage={v['UsagePage']}, BitSize={v['BitSize']}, Count={v['ReportCount']}, Range={v.get('Range') or v.get('NotRange')}, LogMin={v['LogicalMin']}, LogMax={v['LogicalMax']}")

        if c.get('OutputButtonCaps'):
            print("  --- Output Buttons ---")
            for b in c['OutputButtonCaps']:
                print(f"    ReportID={b['ReportID']}, UsagePage={b['UsagePage']}, BitField={b['BitField']}, Range={b.get('Range') or b.get('NotRange')}")

        if c.get('FeatureValueCaps'):
            print("  --- Feature Values ---")
            for v in c['FeatureValueCaps']:
                print(f"    ReportID={v['ReportID']}, UsagePage={v['UsagePage']}, BitSize={v['BitSize']}, Count={v['ReportCount']}, Range={v.get('Range') or v.get('NotRange')}, LogMin={v['LogicalMin']}, LogMax={v['LogicalMax']}")

        if c.get('FeatureReports'):
            print("  --- Read Feature Reports ---")
            for k, val in c['FeatureReports'].items():
                print(f"    {k}: {val}")

if __name__ == '__main__':
    main()
