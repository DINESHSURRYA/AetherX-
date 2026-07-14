import os

_reader = None

def _get_reader():
    global _reader
    if _reader is None:
        import easyocr
        _reader = easyocr.Reader(['en'])
    return _reader

def extract_text_from_document(file_path: str) -> str:
    """
    Team 1: OCR & Document Ingestion
    Extracts text from the provided document. Supports PDF natively.
    """
    if not os.path.exists(file_path):
        return "Error: File not found."

    ext = file_path.lower().split('.')[-1]
    extracted_text = ""

    if ext == 'pdf':
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(file_path)
            for page in doc:
                extracted_text += page.get_text("text") + "\n"
        except ImportError:
            extracted_text = f"[PyMuPDF not installed] Mocked OCR text from {file_path}"
        except Exception as e:
            extracted_text = f"Error extracting PDF: {e}"
    else:
        try:
            reader = _get_reader()
            result = reader.readtext(file_path, detail=0)
            extracted_text = "\n".join(result)
        except ImportError:
            extracted_text = f"[EasyOCR not installed] Mocked OCR text from {file_path}"
        except Exception as e:
            extracted_text = f"Error extracting image: {e}"

    return extracted_text.strip()
