"""Export utilities for converting documents to PDF, Word, etc."""
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


def text_to_pdf(text: str, filename: str = "document.pdf") -> BytesIO:
    """Convert text to PDF format."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#1e293b',
        spaceAfter=12,
        borderWidth=0,
        borderPadding=0,
        borderColor='#667eea',
        borderPaddingBottom=6,
    )
    
    heading1_style = ParagraphStyle(
        'CustomHeading1',
        parent=styles['Heading1'],
        fontSize=16,
        textColor='#667eea',
        spaceAfter=10,
        spaceBefore=12,
    )
    
    heading2_style = ParagraphStyle(
        'CustomHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#475569',
        spaceAfter=8,
        spaceBefore=10,
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        spaceAfter=6,
    )
    
    story = []
    
    # Split text into lines and process
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            story.append(Spacer(1, 6))
            i += 1
            continue
        
        # Check for headers (markdown style or plain)
        if line.startswith('# '):
            story.append(Paragraph(line[2:], title_style))
            story.append(Spacer(1, 12))
        elif line.startswith('## '):
            story.append(Paragraph(line[3:], heading1_style))
            story.append(Spacer(1, 8))
        elif line.startswith('### '):
            story.append(Paragraph(line[4:], heading2_style))
            story.append(Spacer(1, 6))
        elif len(line) > 0 and line[0].isupper() and len(line) < 100 and not line.endswith('.'):
            # Might be a heading (short, uppercase, no period)
            story.append(Paragraph(line, heading1_style))
            story.append(Spacer(1, 8))
        else:
            # Regular paragraph - escape HTML and format
            escaped = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            # Convert markdown bold
            escaped = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', escaped)
            story.append(Paragraph(escaped, normal_style))
        
        i += 1
    
    doc.build(story)
    buffer.seek(0)
    return buffer


def text_to_word(text: str, filename: str = "document.docx") -> BytesIO:
    """Convert text to Word document format."""
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            doc.add_paragraph()
            i += 1
            continue
        
        # Check for headers
        if line.startswith('# '):
            p = doc.add_heading(line[2:], level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif line.startswith('## '):
            p = doc.add_heading(line[3:], level=2)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif line.startswith('### '):
            p = doc.add_heading(line[4:], level=3)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif len(line) > 0 and line[0].isupper() and len(line) < 100 and not line.endswith('.'):
            # Might be a heading
            p = doc.add_heading(line, level=2)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        else:
            # Regular paragraph
            p = doc.add_paragraph()
            # Process markdown bold
            parts = re.split(r'(\*\*.+?\*\*)', line)
            for part in parts:
                if part.startswith('**') and part.endswith('**'):
                    run = p.add_run(part[2:-2])
                    run.bold = True
                else:
                    p.add_run(part)
        
        i += 1
    
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer






