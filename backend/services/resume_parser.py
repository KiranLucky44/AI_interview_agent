import io
from typing import Union
import PyPDF2
from docx import Document


class ResumeParser:
    """Parse resume from PDF or DOCX files"""
    
    def parse(self, file_content: bytes, filename: str) -> str:
        """Parse resume file and extract text"""
        if not filename:
            raise ValueError("Filename is required")
        
        # Handle filename with or without extension
        filename_lower = filename.lower()
        if '.' in filename_lower:
            file_ext = filename_lower.split('.')[-1]
        else:
            # Try to detect from content
            if file_content.startswith(b'%PDF'):
                file_ext = 'pdf'
            elif file_content.startswith(b'PK'):
                file_ext = 'docx'
            else:
                raise ValueError("Could not determine file type. Please use PDF or DOCX format.")
        
        if file_ext == 'pdf':
            return self._parse_pdf(file_content)
        elif file_ext in ['docx', 'doc']:
            return self._parse_docx(file_content)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}. Please upload a PDF or DOCX file.")
    
    def _parse_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF"""
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file, strict=False)
            
            if len(pdf_reader.pages) == 0:
                raise ValueError("PDF file appears to be empty or corrupted")
            
            text = ""
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    print(f"Warning: Could not extract text from page {page_num + 1}: {e}")
                    continue
            
            if not text.strip():
                raise ValueError("Could not extract any text from PDF. The file might be image-based or corrupted.")
            
            return text.strip()
        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Error reading PDF file: {str(e)}")
    
    def _parse_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX"""
        try:
            doc_file = io.BytesIO(file_content)
            doc = Document(doc_file)
            
            text = ""
            for paragraph in doc.paragraphs:
                if paragraph.text:
                    text += paragraph.text + "\n"
            
            # Also try to extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text:
                            text += cell.text + " "
                    text += "\n"
            
            if not text.strip():
                raise ValueError("Could not extract any text from DOCX file. The file might be empty or corrupted.")
            
            return text.strip()
        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Error reading DOCX file: {str(e)}")

