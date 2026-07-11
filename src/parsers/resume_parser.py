import os
import re
from docx import Document

from src.parsers.pdf_parser import extract_text_from_pdf
from src.features.feature_engineering import extract_resume_features


def extract_text_from_docx(file_path):
    text = ""

    try:
        document = Document(file_path)

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        return text.strip()

    except Exception as e:
        print(f"DOCX parsing error: {e}")
        return ""


def extract_text_from_txt(file_path):
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            return file.read().strip()

    except Exception as e:
        print(f"TXT parsing error: {e}")
        return ""


def parse_resume(file_path):
    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_text_from_pdf(file_path)

    if extension == ".docx":
        return extract_text_from_docx(file_path)

    if extension == ".txt":
        return extract_text_from_txt(file_path)

    raise ValueError("Unsupported file format. Use PDF, DOCX, or TXT.")


def extract_email(text):
    matches = re.findall(
        r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
        text
    )
    return matches[0] if matches else ""


def extract_phone(text):
    matches = re.findall(r"(\+?\d[\d\s\-()]{8,}\d)", text)
    return matches[0] if matches else ""


def extract_linkedin(text):
    matches = re.findall(r"(https?://)?(www\.)?linkedin\.com/[^\s]+", text)
    return "linkedin profile found" if matches else ""


def extract_github(text):
    matches = re.findall(r"(https?://)?(www\.)?github\.com/[^\s]+", text)
    return "github profile found" if matches else ""


def extract_name(text):
    lines = text.splitlines()

    for line in lines[:7]:
        line = line.strip()

        if line and len(line.split()) <= 4:
            if not any(char.isdigit() for char in line):
                if "@" not in line and "linkedin" not in line.lower():
                    return line

    return ""


def parse_resume_metadata(file_path):
    text = parse_resume(file_path)
    features = extract_resume_features(text)

    return {
        "file_path": file_path,
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "linkedin": extract_linkedin(text),
        "github": extract_github(text),
        "raw_text": text,
        **features
    }