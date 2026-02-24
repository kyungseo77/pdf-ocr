import os
import easyocr
import io
import numpy as np
import cv2
from pdf2image import convert_from_path
from PIL import Image

# Poppler 경로 설정
POPPLER_PATH = r'D:\tools\poppler-25.12.0\Library\bin'

def run_easyocr_experiment(pdf_path, output_dir='output_easyocr', max_pages=3):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    filename_base = os.path.splitext(os.path.basename(pdf_path))[0]
    output_txt_path = os.path.join(output_dir, f"{filename_base}_easyocr.txt")
    
    print(f"Loading PDF (Max {max_pages} pages): {pdf_path}")
    try:
        # Lower DPI to speed up CPU processing
        pages = convert_from_path(pdf_path, dpi=120, poppler_path=POPPLER_PATH, first_page=1, last_page=max_pages)
    except Exception as e:
        print(f"PDF Conversion failed: {e}")
        return

    # Initialize EasyOCR Reader
    # gpu=False if no CUDA, True if CUDA available. Safe to set False for compatibility.
    reader = easyocr.Reader(['ko', 'en'], gpu=False, verbose=False) 
    
    full_text = ""
    
    print("\n[EasyOCR Experiment Start]")
    for i, page in enumerate(pages):
        print(f"  - Processing Page {i+1}...")
        
        # Convert PIL to bytes for EasyOCR or numpy
        open_cv_image = np.array(page)
        
        # EasyOCR text extraction
        # paragraph=True helps merge lines, but we want to check raw spacing first.
        # detail=0 returns simple list of text.
        results = reader.readtext(open_cv_image, detail=0, paragraph=True)
        
        page_text = "\n".join(results)
        full_text += f"--- Page {i+1} ---\n{page_text}\n\n"
        
    with open(output_txt_path, "w", encoding='utf-8') as f:
        f.write(full_text)
        
    print(f"[EasyOCR Experiment Complete] Saved to: {output_txt_path}")
    
    # Print a snippet for verification
    print("\n--- Snippet (First 300 chars) ---")
    print(full_text[:300])

if __name__ == "__main__":
    src_dir = 'src'
    target_pdf = "Notes_260208_143243.pdf" 
    pdf_path = os.path.join(src_dir, target_pdf)
    
    if os.path.exists(pdf_path):
        run_easyocr_experiment(pdf_path)
    else:
        print(f"File not found: {pdf_path}")
