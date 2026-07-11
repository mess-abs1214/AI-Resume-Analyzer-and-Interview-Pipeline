import pandas as pd

# Dataset path
file_path = r"D:\AI Resume Analyzer + Interview Pipeline\P1-AI Resume Analyzer\datasets\01_ai_powered_resume_screening_2025\AI_Resume_Screening.csv"

# Read dataset
df = pd.read_csv(file_path)
print("=" * 80)
print("AI POWERED RESUME SCREENING DATASET")
print("=" * 80)

print("\n1. Shape")
print(df.shape)

print("\n2. Column Names")
print(df.columns.tolist())

print("\n3. First 5 Rows")
print(df.head())

print("\n4. Dataset Information")
print(df.info())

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