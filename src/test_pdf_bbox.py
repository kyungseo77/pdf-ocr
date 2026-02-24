import os
import io
import numpy as np
from PIL import Image
from pdf2image import convert_from_path
import easyocr
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import red, blue, Color
from reportlab.lib.utils import ImageReader

POPPLER_PATH = r'D:\tools\poppler-25.12.0\Library\bin'
FONT_PATH = r'C:\Windows\Fonts\malgun.ttf'
FONT_NAME = 'MalgunGothic'

from easyocr_to_pdf import group_text_by_lines

def create_debug_pdf(pdf_path, output_path, dpi=150):
    reader = easyocr.Reader(['ko', 'en'], gpu=False, verbose=False)
    pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))
    
    c = canvas.Canvas(output_path)
    
    # Process just the first page
    images = convert_from_path(pdf_path, dpi=dpi, poppler_path=POPPLER_PATH, first_page=1, last_page=1)
    
    image = images[0]
    width, height = image.size
    c.setPageSize((width, height))
    c.drawImage(ImageReader(image), 0, 0, width=width, height=height)
    
    open_cv_image = np.array(image)
    results = reader.readtext(open_cv_image, detail=1, paragraph=False)
    
    merged_lines = group_text_by_lines(results)
    
    # Draw boxes and text
    for line in merged_lines:
        text = line['text']
        x = line['x']
        y_top = line['y']
        h = max(line['h'], 1)
        w = line['w']
        
        # Draw red bounding box (visualizing EasyOCR box)
        c.setStrokeColor(red)
        c.setLineWidth(1)
        # ReportLab Y is from bottom. Bbox bottom Y = height - (y_top + h)
        box_y_bottom = height - (y_top + h)
        c.rect(x, box_y_bottom, w, h, fill=0, stroke=1)
        
        # Calculate text positioning
        # To align text perfectly, let's stretch it to fit the box's w.
        font_size = h * 0.9  # Reduce slightly to prevent clipping
        baseline_y = box_y_bottom + (h * 0.15) # 15% from bottom of box for baseline
        
        real_text_width = c.stringWidth(text, FONT_NAME, font_size)
        if real_text_width > 0:
            scale = (w / real_text_width) * 100.0
        else:
            scale = 100.0
            
        t = c.beginText()
        # Make the text visible and blue to compare with the image text
        t.setTextRenderMode(0) 
        t.setFillColor(Color(0, 0, 1, alpha=0.5)) 
        
        t.setFont(FONT_NAME, font_size)
        t.setHorizScale(scale)
        t.setTextOrigin(x, baseline_y)
        t.textLine(text)
        c.drawText(t)

    c.showPage()
    c.save()
    print(f"Saved debug PDF to: {output_path}")

if __name__ == "__main__":
    pdf_path = os.path.join('src', "Notes_260208_143243.pdf")
    output_path = os.path.join('output', "Notes_260208_143243_debug.pdf")
    create_debug_pdf(pdf_path, output_path)
