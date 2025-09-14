"""
Simple Document Converter for War & Peace Blog
Converts documents to plain text without complex formatting
"""

import os
import tempfile
import re
from pathlib import Path

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    import markdown
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False

class DocumentConverter:
    def __init__(self):
        pass
    
    def convert_document(self, file_content: bytes, filename: str) -> tuple:
        """Convert document to plain text"""
        try:
            file_extension = filename.lower().split('.')[-1] if '.' in filename else ''
            
            if file_extension == 'docx':
                return self._convert_docx(file_content)
            elif file_extension == 'pdf':
                return self._convert_pdf(file_content)
            elif file_extension in ['md', 'markdown']:
                return self._convert_markdown(file_content)
            else:
                return None, None, f"Unsupported file format: {file_extension}"
                
        except Exception as e:
            return None, None, f"Error converting document: {str(e)}"
    
    def _convert_docx(self, file_content: bytes) -> tuple:
        """Convert Word document to plain text"""
        if not DOCX_AVAILABLE:
            return None, None, "python-docx not available"
        
        try:
            with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as temp_file:
                temp_file.write(file_content)
                temp_file.flush()
                
                doc = Document(temp_file.name)
                
                # Extract title from first paragraph or filename
                title = "Untitled Document"
                if doc.paragraphs and doc.paragraphs[0].text.strip():
                    title = doc.paragraphs[0].text.strip()[:100]
                
                # Extract all text content
                content_parts = []
                for paragraph in doc.paragraphs:
                    text = paragraph.text.strip()
                    if text:
                        content_parts.append(text)
                
                content = '\n\n'.join(content_parts)
                
                return title, content, None
                
        except Exception as e:
            return None, None, f"Error processing Word document: {str(e)}"
        finally:
            try:
                os.unlink(temp_file.name)
            except:
                pass
    
    def _convert_pdf(self, file_content: bytes) -> tuple:
        """Convert PDF to plain text"""
        if not PDF_AVAILABLE:
            return None, None, "PyPDF2 not available"
        
        try:
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
                temp_file.write(file_content)
                temp_file.flush()
                
                with open(temp_file.name, 'rb') as pdf_file:
                    pdf_reader = PyPDF2.PdfReader(pdf_file)
                    
                    # Extract title
                    title = "Untitled Document"
                    if pdf_reader.metadata and pdf_reader.metadata.title:
                        title = pdf_reader.metadata.title
                    
                    # Extract all text
                    content_parts = []
                    for page in pdf_reader.pages:
                        text = page.extract_text()
                        if text.strip():
                            content_parts.append(text.strip())
                    
                    # Use first line as title if no metadata title
                    if title == "Untitled Document" and content_parts:
                        first_line = content_parts[0].split('\n')[0].strip()
                        if len(first_line) < 100:
                            title = first_line
                    
                    content = '\n\n'.join(content_parts)
                    
                    return title, content, None
                    
        except Exception as e:
            return None, None, f"Error processing PDF: {str(e)}"
        finally:
            try:
                os.unlink(temp_file.name)
            except:
                pass
    
    def _convert_markdown(self, file_content: bytes) -> tuple:
        """Convert Markdown file to formatted HTML"""
        if not MARKDOWN_AVAILABLE:
            return None, None, "Markdown library not available"
        
        try:
            # Decode the file content
            content = file_content.decode('utf-8')
            
            # Extract title from first line or first heading
            title = "Untitled Document"
            lines = content.split('\n')
            
            for line in lines:
                line = line.strip()
                if line.startswith('# '):
                    title = line[2:].strip()
                    break
                elif line.startswith('# ') == False and line and not line.startswith('#'):
                    # If first non-empty line is not a heading, use it as title
                    if len(line) < 100:
                        title = line
                    break
            
            # Convert markdown to HTML with War & Peace styling
            formatted_content = self._format_markdown_for_blog(content)
            
            return title, formatted_content, None
                    
        except Exception as e:
            return None, None, f"Error processing Markdown: {str(e)}"
    
    def _format_markdown_for_blog(self, markdown_content: str) -> str:
        """Format markdown content with War & Peace blog styling"""
        
        # Convert basic markdown to HTML with custom styling
        html_parts = []
        lines = markdown_content.split('\n')
        current_section = []
        in_citations = False
        
        for line in lines:
            line_stripped = line.strip()
            
            # Handle different markdown elements
            if line_stripped.startswith('# '):
                # Main title - skip if it's the first one (already used as post title)
                if current_section:
                    title_text = line_stripped[2:]
                    html_parts.append(f'<h1 style="color: #8B5A3C; font-size: 2.5rem; font-weight: bold; margin: 3rem 0 1.5rem 0; border-bottom: 3px solid #8B5A3C; padding-bottom: 0.5rem;">{title_text}</h1>')
                current_section = []
                
            elif line_stripped.startswith('## '):
                # Subtitle/Chapter
                if current_section:
                    html_parts.append('<p style="line-height: 1.6; margin: 1rem 0; text-align: justify;">' + ' '.join(current_section) + '</p>')
                subtitle_text = line_stripped[3:]
                html_parts.append(f'<h2 style="color: #8B5A3C; font-size: 1.8rem; font-weight: 600; margin: 3rem 0 1.5rem 0; border-left: 4px solid #8B5A3C; padding-left: 1rem;">{subtitle_text}</h2>')
                current_section = []
                
            elif line_stripped.startswith('### '):
                # Sub-chapter
                if current_section:
                    html_parts.append('<p style="line-height: 1.6; margin: 1rem 0; text-align: justify;">' + ' '.join(current_section) + '</p>')
                subheading_text = line_stripped[4:]
                html_parts.append(f'<h3 style="color: #8B5A3C; font-size: 1.4rem; font-weight: 600; margin: 2.5rem 0 1rem 0;">{subheading_text}</h3>')
                current_section = []
                
            elif line_stripped.lower() in ['citations', 'bibliography', 'references', 'βιβλιογραφία', 'πηγές']:
                # Citations section
                if current_section:
                    html_parts.append('<p style="line-height: 1.6; margin: 1rem 0; text-align: justify;">' + ' '.join(current_section) + '</p>')
                html_parts.append('<div style="background: #f9f9f9; padding: 25px; border-left: 4px solid #8B5A3C; margin: 40px 0; border-radius: 8px;"><h3 style="color: #8B5A3C; margin-bottom: 20px;">📖 Βιβλιογραφία & Πηγές</h3><ol style="list-style-type: decimal; padding-left: 20px; line-height: 1.8;">')
                in_citations = True
                current_section = []
                
            elif line_stripped.startswith('- ') and in_citations:
                # Citation item
                citation_text = line_stripped[2:]
                html_parts.append(f'<li style="margin-bottom: 12px;">{citation_text}</li>')
                
            elif line_stripped.startswith('---') or line_stripped.startswith('***'):
                # Horizontal rule / section break
                if current_section:
                    html_parts.append('<p style="line-height: 1.6; margin: 1rem 0; text-align: justify;">' + ' '.join(current_section) + '</p>')
                html_parts.append('<hr style="border: none; border-top: 2px solid #8B5A3C; margin: 2rem 0; width: 50%; margin-left: auto; margin-right: auto;">')
                current_section = []
                
            elif line_stripped == '':
                # Empty line - end current paragraph
                if current_section:
                    html_parts.append('<p style="line-height: 1.6; margin: 1rem 0; text-align: justify;">' + ' '.join(current_section) + '</p>')
                    current_section = []
                    
            else:
                # Regular text line
                if line_stripped:
                    # Handle basic markdown formatting
                    formatted_line = self._format_inline_markdown(line_stripped)
                    current_section.append(formatted_line)
        
        # Don't forget the last section
        if current_section:
            html_parts.append('<p style="line-height: 1.6; margin: 1rem 0; text-align: justify;">' + ' '.join(current_section) + '</p>')
        
        # Close citations section if it was opened
        if in_citations and not any('</ol>' in part for part in html_parts[-3:]):
            html_parts.append('</ol></div>')
        
        return '\n\n'.join(html_parts)
    
    def _format_inline_markdown(self, text: str) -> str:
        """Format inline markdown elements like bold, italic, etc."""
        import re
        
        # Bold text
        text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'__(.*?)__', r'<strong>\1</strong>', text)
        
        # Italic text  
        text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
        text = re.sub(r'_(.*?)_', r'<em>\1</em>', text)
        
        # Code spans
        text = re.sub(r'`(.*?)`', r'<code style="background: #f1f1f1; padding: 2px 4px; border-radius: 3px;">\1</code>', text)
        
        # Links
        text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" style="color: #8B5A3C; text-decoration: underline;" target="_blank">\1</a>', text)
        
        return text

# Create converter instance
converter = DocumentConverter()