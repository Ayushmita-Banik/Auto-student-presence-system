import pandas as pd
import os

print("=== ATTENDANCE RECORDS ===")

csv_file = "attendance.csv"

if os.path.exists(csv_file):
    try:
        df = pd.read_csv(csv_file)
        print(f"Total records: {len(df)}")
        print("\nRecent attendance:")
        print(df.tail(10))  # Show last 10 records
        
        print(f"\nSummary:")
        print(f"Unique people: {df['Name'].nunique()}")
        print(f"Dates covered: {df['Date'].nunique()}")
        
    except Exception as e:
        print(f"Error reading file: {e}")
else:
    print("No attendance records found yet!")