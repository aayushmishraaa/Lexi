import docx
import PyPDF2
from typing import Tuple
import io


class DocumentProcessor:
    """Service for processing uploaded documents - UOIONHHC"""
    
    @staticmethod
    def extract_text_from_docx(file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(io.BytesIO(file_content))
            text = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text.append(paragraph.text)
            return "\n\n".join(text)
        except Exception as e:
            raise Exception(f"Error extracting text from DOCX: {str(e)}")
    
    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = []
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text.strip():
                    text.append(page_text)
            return "\n\n".join(text)
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def extract_text(filename: str, file_content: bytes) -> str:
        """Extract text from uploaded file based on extension"""
        if filename.endswith('.docx'):
            return DocumentProcessor.extract_text_from_docx(file_content)
        elif filename.endswith('.pdf'):
            return DocumentProcessor.extract_text_from_pdf(file_content)
        else:
            raise Exception(f"Unsupported file format: {filename}")
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 8000) -> list[str]:
        """
        Chunk long documents for processing.
        Splits on paragraph boundaries to maintain context.
        """
        if len(text) <= chunk_size:
            return [text]
        
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = []
        current_size = 0
        
        for para in paragraphs:
            para_size = len(para)
            if current_size + para_size > chunk_size and current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_size = para_size
            else:
                current_chunk.append(para)
                current_size += para_size
        
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks
