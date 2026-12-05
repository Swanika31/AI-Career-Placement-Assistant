from io import BytesIO
from PyPDF2 import PdfReader
from docx import Document


def extract_resume_text(file_bytes, filename):

    extension = filename.rsplit(".", 1)[-1].lower()

    if extension == "pdf":

        reader = PdfReader(BytesIO(file_bytes))

        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

    elif extension == "docx":

        document = Document(BytesIO(file_bytes))

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    else:
        raise ValueError("Only PDF and DOCX files are supported.")

    if not text.strip():
        raise ValueError(
            "No readable text found. Please upload a text-based resume."
        )

    return text