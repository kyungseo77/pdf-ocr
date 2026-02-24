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

def group_text_by_lines(results, y_tolerance=15, x_tolerance=20):
    """
    Groups EasyOCR results into lines based on Y-coordinates.
    
    Args:
        results: List of tuples (bbox, text, prob) from EasyOCR
        y_tolerance: Max vertical difference to be considered same line
        x_tolerance: Min horizontal distance to add a space
        
    Returns:
        List of dicts: [{'text': 'merged line', 'x': x, 'y': y, 'h': h, 'w': w}, ...]
    """
    # Sort by Y-coordinate of top-left corner
    # EasyOCR bbox: [[tl_x, tl_y], [tr_x, tr_y], [br_x, br_y], [bl_x, bl_y]]
    sorted_results = sorted(results, key=lambda r: (r[0][0][1] + r[0][3][1]) / 2) # Sort by center Y

    lines = []
    current_line = []
    
    for item in sorted_results:
        bbox, text, prob = item
        tl, tr, br, bl = bbox
        center_y = (tl[1] + bl[1]) / 2
        
        if not current_line:
            current_line.append(item)
            continue
            
        # Check if item belongs to current line
        # Compare with the average Y of the current line
        line_y_sum = sum((i[0][0][1] + i[0][3][1]) / 2 for i in current_line)
        line_y_avg = line_y_sum / len(current_line)
        
        if abs(center_y - line_y_avg) < y_tolerance:
            current_line.append(item)
        else:
            # Finish current line
            lines.append(current_line)
            current_line = [item]
            
    if current_line:
        lines.append(current_line)

    # Process each line: Sort by X and merge
    merged_lines = []
    for line_items in lines:
        # Sort by top-left X
        line_items.sort(key=lambda r: r[0][0][0])
        
        full_text = ""
        min_x = line_items[0][0][0][0] # First item TL X
        max_x = line_items[-1][0][1][0] # Last item TR X
        
        # Calculate approximate Y and Height for the line
        # Use average top-left Y and average height
        avg_tl_y = sum(i[0][0][1] for i in line_items) / len(line_items)
        avg_height = sum(abs(i[0][3][1] - i[0][0][1]) for i in line_items) / len(line_items)
        
        # Merge text
        last_right_x = line_items[0][0][1][0]
        full_text = line_items[0][1]
        
        for i in range(1, len(line_items)):
            curr_item = line_items[i]
            curr_left_x = curr_item[0][0][0]
            curr_text = curr_item[1]
            
            # Check distance
            dist = curr_left_x - last_right_x
            if dist > 5: # Threshold for space? Maybe smaller or dynamic
                # If dist implies a space, add it.
                # Heuristic: if dist > 0.2 * height (approx char width), add space
                # Let's just assume simple logic for now: always add space if disconnected
                full_text += " " + curr_text
            else:
                full_text += curr_text # Sometimes easyocr splits single word
            
            last_right_x = curr_item[0][1][0]
            
        merged_lines.append({
            'text': full_text,
            'x': min_x,
            'y': avg_tl_y, # Top-left Y
            'h': avg_height,
            'w': max_x - min_x
        })
        
    return merged_lines

def create_searchable_pdf_with_easyocr_improved(pdf_path, output_path, dpi=150, batch_size=10, max_pages=None):
    print(f"Start processing (Improved): {pdf_path}")
    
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
        print(f"Font registration warning: {e}")
        return

    c = canvas.Canvas(output_path)
    
    # Process only first 3 pages for quick verification if needed, or full
    # For now, let's do full or batch. User asked for improvement, let's do full.
    
    for start_page in range(1, total_pages + 1, batch_size):
        end_page = min(start_page + batch_size - 1, total_pages)
        print(f"Processing batch: Pages {start_page} to {end_page}...")
        
        try:
            images = convert_from_path(pdf_path, dpi=dpi, poppler_path=POPPLER_PATH, first_page=start_page, last_page=end_page)
        except Exception as e:
            print(f"Batch conversion failed: {e}")
            continue

        for i, image in enumerate(images):
            # The image size is in pixels based on conversion DPI
            img_w_px, img_h_px = image.size
            
            # PDF dimensions are always in points (72 points = 1 inch)
            # We scale the page size to match the literal pixel dimensions
            # so that x,y coordinates from EasyOCR (in pixels) map 1:1.
            # However, ReportLab defaults to points.
            c.setPageSize((img_w_px, img_h_px))
            c.drawImage(ImageReader(image), 0, 0, width=img_w_px, height=img_h_px)
            
            open_cv_image = np.array(image)
            results = reader.readtext(open_cv_image, detail=1, paragraph=False)
            
            merged_lines = group_text_by_lines(results)
            
            c.setFillColor(black)
            
            for line in merged_lines:
                text = line['text']
                x_px = line['x']
                y_top_px = line['y']
                h_px = max(line['h'], 1)
                w_px = max(line['w'], 1)
                
                # ReportLab Y is from bottom
                y_bottom_px = img_h_px - (y_top_px + h_px)
                
                # We need Font Size to match pixel height
                font_size = h_px
                
                # The text baseline is typically ~15% above the bottom of the bounding box
                baseline_y = y_bottom_px + (h_px * 0.15)
                
                real_text_width = c.stringWidth(text, FONT_NAME, font_size)
                # Avoid division by zero
                scale = (w_px / max(real_text_width, 1)) * 100.0
                
                t = c.beginText()
                t.setTextRenderMode(3) # Invisible
                t.setFont(FONT_NAME, font_size)
                t.setHorizScale(scale)
                t.setTextOrigin(x_px, baseline_y)
                t.textLine(text)
                c.drawText(t)

            c.showPage()
            
        del images
        
    c.save()
    print(f"Saved searchable PDF (Improved) to: {output_path}")

if __name__ == "__main__":
    src_dir = 'src'
    target_pdf = "Notes_260208_143243.pdf" 
    pdf_path = os.path.join(src_dir, target_pdf)
    output_path = os.path.join('output', "Notes_260208_143243_improved_v2.pdf")
    
    if not os.path.exists('output'):
        os.makedirs('output')
        
    if os.path.exists(pdf_path):
        # Allow testing first 3 pages by modifying range manually or passing argument
        # For now, default to full processing but let's limit in code if needed for testing
        # We will override the function to just do 3 pages for the user request
        create_searchable_pdf_with_easyocr_improved(pdf_path, output_path)
    else:
        print(f"File not found: {pdf_path}")
