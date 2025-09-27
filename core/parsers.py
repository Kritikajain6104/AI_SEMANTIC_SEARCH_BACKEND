# core/parsers.py
import PyPDF2

def parse_pdf(file_path):
    """
    Extracts text content from a given PDF file.
    """
    text = ""
    try:
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF file: {e}")
        return None

def parse_txt(file_path):
    """
    Extracts text content from a given TXT file.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"Error reading TXT file: {e}")
        return None