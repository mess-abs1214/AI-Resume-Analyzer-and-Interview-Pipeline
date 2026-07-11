import fitz


def extract_text_from_pdf(file_path):
    text = ""

    try:
        document = fitz.open(file_path)

        for page in document:
            text += page.get_text()

        document.close()
        return text.strip()

    except Exception as e:
        print(f"PDF parsing error: {e}")
        return ""