from pathlib import Path

pdf_folder = Path(r"D:\AI Resume Analyzer + Interview Pipeline\P1-AI Resume Analyzer\datasets\02_resume_pdf_dataset\data")

pdf_files = list(pdf_folder.rglob("*.pdf"))

print("Total PDF resumes:", len(pdf_files))

print("\nFirst 10 PDF files:")
for file in pdf_files[:10]:
    print(file)

print("\nCategories:")
for folder in pdf_folder.iterdir():
    if folder.is_dir():
        count = len(list(folder.glob("*.pdf")))
        print(folder.name, ":", count)