import os
import io
import numpy as np
from PIL import Image
from pdf2image import convert_from_path
import easyocr
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import black
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader as PyPDFReader

# Configuration
POPPLER_PATH = r'D:\tools\poppler-25.12.0\Library\bin'
FONT_PATH = r'C:\Windows\Fonts\malgun.ttf'
FONT_NAME = 'MalgunGothic'

def create_searchable_pdf_exact_boxes(pdf_path, output_path, dpi=150, batch_size=10, max_pages=None):
    print(f"Start processing (Exact Boxes): {pdf_path}")
    
    try:
        pdf_reader = PyPDFReader(pdf_path)
        total_pages = len(pdf_reader.pages)
        if max_pages:
            total_pages = min(total_pages, max_pages)
        print(f"Total pages to process: {total_pages}")
    except Exception as e:
        print(f"Failed to read PDF info: {e}")
        return

    reader = easyocr.Reader(['ko', 'en'], gpu=False, verbose=False)

    try:
        pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))
    except Exception as e:
        print(f"Font registration failure: {e}")
        return

    c = canvas.Canvas(output_path)
    
    for start_page in range(1, total_pages + 1, batch_size):
        end_page = min(start_page + batch_size - 1, total_pages)
        print(f"Processing batch: Pages {start_page} to {end_page}...")
        
        try:
            images = convert_from_path(pdf_path, dpi=dpi, poppler_path=POPPLER_PATH, first_page=start_page, last_page=end_page)
        except Exception as e:
            print(f"Batch conversion failed: {e}")
            continue

        for i, image in enumerate(images):
            img_w_px, img_h_px = image.size
            
            c.setPageSize((img_w_px, img_h_px))
            c.drawImage(ImageReader(image), 0, 0, width=img_w_px, height=img_h_px)
            
            open_cv_image = np.array(image)
            # Detail=1 gives bounding boxes
            # paragraph=False prevents EasyOCR from merging boxes itself, keeping tight bounds!
            # width_ths=0.1 strictly limits horizontal merge distance, breaking long strings into individual words.
            results = reader.readtext(open_cv_image, detail=1, paragraph=False, width_ths=0.1)
            
            c.setFillColor(black)
            
            for (bbox, text, prob) in results:
                tl, tr, br, bl = bbox
                
                # Get clean coordinates
                x_px = float(tl[0])
                y_top_px = float(tl[1])
                w_px = float(tr[0] - tl[0])
                h_px = float(bl[1] - tl[1])
                
                # Minimum sizes to prevent errors
                w_px = max(w_px, 1.0)
                h_px = max(h_px, 1.0)
                
                # ReportLab Y is from bottom. Bbox bottom Y = height - (y_top + h)
                y_bottom_px = img_h_px - (y_top_px + h_px)
                
                # Font size matches height of the box
                font_size = h_px
                
                # Adjust baseline slightly up from the very bottom of the bounding box
                # Usually characters sit a bit above the bounding box bottom line (descent)
                baseline_y = y_bottom_px# + (h_px * 0.15)
                
                # Render character by character to ensure exact highlighting for substrings
                char_count = len(text)
                if char_count == 0:
                    continue
                
                current_x = x_px
                # Distribute width equally among characters to ensure predictable highlighting
                # For searchability, exact proportional font metrics inside a stretched bounding box
                # often cause misalignment. Equal distribution guarantees each char gets a fair slice.
                char_allocated_w = w_px / char_count if char_count > 0 else 0
                
                # We still need the font's natural char width for ReportLab scaling
                char_widths = [c.stringWidth(char, FONT_NAME, font_size) for char in text]
                
                for i, char in enumerate(text):
                    if char.isspace():
                        current_x += char_allocated_w
                        continue
                    
                    # Calculate horizontal scale for this specific character
                    char_scale = (char_allocated_w / max(char_widths[i], 1.0)) * 100.0
                    
                    t = c.beginText()
                    t.setTextRenderMode(3) # Invisible
                    t.setFont(FONT_NAME, font_size)
                    t.setHorizScale(char_scale)
                    t.setTextOrigin(current_x, baseline_y)
                    t.textLine(char)
                    c.drawText(t)
                    
                    current_x += char_allocated_w

            c.showPage()
        
        del images
        
    c.save()
    print(f"Saved exact-box searchable PDF to: {output_path}")

if __name__ == "__main__":
    src_dir = 'src'
    target_pdf = "Notes_260208_143243.pdf" 
    pdf_path = os.path.join(src_dir, target_pdf)
    output_path = os.path.join('output', "Notes_260208_143243_searchable_final.pdf")
    
    if not os.path.exists('output'):
        os.makedirs('output')
        
    if os.path.exists(pdf_path):
        create_searchable_pdf_exact_boxes(pdf_path, output_path, max_pages=None)
    else:
        print(f"File not found: {pdf_path}")
