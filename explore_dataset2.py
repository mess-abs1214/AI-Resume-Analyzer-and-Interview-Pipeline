import pandas as pd

file_path = r"D:\AI Resume Analyzer + Interview Pipeline\P1-AI Resume Analyzer\datasets\02_resume_pdf_dataset\Resume\Resume.csv"

df = pd.read_csv(file_path)

print("="*80)
print("DATASET 2")
print("="*80)

print("\nShape")
print(df.shape)

print("\nColumns")
print(df.columns.tolist())

print("\nHead")
print(df.head())

print("\nInfo")
print(df.info())

print("\nMissing Values")
print(df.isnull().sum())

print("\nDuplicates")
print(df.duplicated().sum())

print("\nData Types")
print(df.dtypes)

print("\nSample Record")
print(df.iloc[0].to_string())