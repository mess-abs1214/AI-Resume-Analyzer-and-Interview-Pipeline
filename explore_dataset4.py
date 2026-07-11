import pandas as pd
import json

csv_path = r"D:\AI Resume Analyzer + Interview Pipeline\P1-AI Resume Analyzer\datasets\04_job_descriptions_2025\job_dataset.csv"
json_path = r"D:\AI Resume Analyzer + Interview Pipeline\P1-AI Resume Analyzer\datasets\04_job_descriptions_2025\job_dataset.json"

# CSV exploration
df = pd.read_csv(csv_path)

print("=" * 80)
print("DATASET 4 : JOB DESCRIPTIONS 2025 - CSV")
print("=" * 80)

print("\n1. Shape")
print(df.shape)

print("\n2. Column Names")
print(df.columns.tolist())

print("\n3. First 5 Rows")
print(df.head())

print("\n4. Dataset Information")
df.info()

print("\n5. Missing Values")
print(df.isnull().sum())

print("\n6. Duplicate Rows")
print(df.duplicated().sum())

print("\n7. Data Types")
print(df.dtypes)

print("\n8. Statistical Summary")
print(df.describe(include="all"))

print("\n9. One Complete Sample Record")
print(df.iloc[0].to_string())


# JSON quick check
print("\n" + "=" * 80)
print("DATASET 4 : JSON FILE CHECK")
print("=" * 80)

try:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("JSON type:", type(data))
    
    if isinstance(data, list):
        print("Total JSON records:", len(data))
        print("First JSON record:")
        print(json.dumps(data[0], indent=4)[:2000])
    
    elif isinstance(data, dict):
        print("JSON keys:", data.keys())
        print("First 2000 chars:")
        print(json.dumps(data, indent=4)[:2000])

except Exception as e:
    print("JSON read error:", e)