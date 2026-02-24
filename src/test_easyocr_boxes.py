import os
import numpy as np
import easyocr
from pdf2image import convert_from_path

POPPLER_PATH = r'D:\tools\poppler-25.12.0\Library\bin'

def test_ocr_params():
    pdf_path = "src/Notes_260208_143243.pdf"
    print("Extracting first page...")
    images = convert_from_path(pdf_path, dpi=150, poppler_path=POPPLER_PATH, first_page=1, last_page=1)
    
    reader = easyocr.Reader(['ko', 'en'], gpu=False, verbose=False)
    open_cv_image = np.array(images[0])
    
    print("\n--- Testing Default ---")
    results = reader.readtext(open_cv_image, detail=1, paragraph=False)
    for bbox, text, prob in results:
        if '민사' in text or '맥' in text or '머리' in text:
            print(f"[{text}] (w: {int(bbox[1][0] - bbox[0][0])})")
        
    print("\n--- Testing x_ths=0.1 (Strict horizontal break) ---")
    results = reader.readtext(open_cv_image, detail=1, paragraph=False, x_ths=0.1)
    for bbox, text, prob in results:
        if '민사' in text or '맥' in text or '머리' in text:
            print(f"[{text}] (w: {int(bbox[1][0] - bbox[0][0])})")
        
    print("\n--- Testing width_ths=0.1 ---")
    results = reader.readtext(open_cv_image, detail=1, paragraph=False, width_ths=0.1)
    for bbox, text, prob in results:
        if '민사' in text or '맥' in text or '머리' in text:
            print(f"[{text}] (w: {int(bbox[1][0] - bbox[0][0])})")

    print("\n--- Testing link_threshold=0.1 ---")
    results = reader.readtext(open_cv_image, detail=1, paragraph=False, link_threshold=0.1)
    for bbox, text, prob in results:
        if '민사' in text or '맥' in text or '머리' in text:
            print(f"[{text}] (w: {int(bbox[1][0] - bbox[0][0])})")
        
    print("\n--- Testing text_threshold=0.8 ---")
    results = reader.readtext(open_cv_image, detail=1, paragraph=False, text_threshold=0.8)
    for bbox, text, prob in results:
        if '민사' in text or '맥' in text or '머리' in text:
            print(f"[{text}] (w: {int(bbox[1][0] - bbox[0][0])})")

if __name__ == "__main__":
    test_ocr_params()
