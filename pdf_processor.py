import fitz


def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages_text = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                pages_text.append(f"--- Page {page_num + 1} ---\n{text.strip()}")
        
        doc.close()
        
        if not pages_text:
            return "No text could be extracted from this PDF."
        
        return "\n\n".join(pages_text)
    
    except Exception as e:
        raise RuntimeError(f"Failed to extract text: {str(e)}")


def get_pdf_info(file_bytes: bytes) -> dict:
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        info = {
            "page_count": len(doc),
            "file_size_kb": round(len(file_bytes) / 1024, 1)
        }
        doc.close()
        return info
    except Exception:
        return {"page_count": 0, "file_size_kb": 0}