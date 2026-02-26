import fitz  # PyMuPDF

def extract_text_from_pdf(file_stream):
    """Extracts text from a PDF file stream using PyMuPDF."""
    text = ""
    try:
        # Open from memory stream (fast, reliable)
        doc = fitz.open(stream=file_stream.read(), filetype="pdf")
        for page in doc:
            text += str(page.get_text())
        doc.close()
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
    return text
