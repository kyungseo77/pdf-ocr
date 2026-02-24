import os
import io
import cv2
import numpy as np
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
from pypdf import PdfWriter, PdfReader

# Tesseract 및 Poppler 경로 설정
TESSERACT_PATH = r'D:\tools\Tesseract-OCR\tesseract.exe'
POPPLER_PATH = r'D:\tools\poppler-25.12.0\Library\bin'

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def preprocess_adaptive(pil_image):
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)
    return Image.fromarray(binary)

def run_resolution_experiment(pdf_path, output_dir='output_resolution', max_pages=3):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    filename_base = os.path.splitext(os.path.basename(pdf_path))[0]
    
    dpis = [200, 150, 100] # Lower DPIS to force characters closer
    
    for dpi in dpis:
        print(f"\n[실험 시작] DPI: {dpi}")
        
        try:
            pages = convert_from_path(pdf_path, dpi=dpi, poppler_path=POPPLER_PATH, first_page=1, last_page=max_pages)
        except Exception as e:
            print(f"PDF 변환 실패 (DPI {dpi}): {e}")
            continue

        output_pdf_path = os.path.join(output_dir, f"{filename_base}_dpi{dpi}.pdf")
        writer = PdfWriter()
        
        # Consistent config: Adaptive + PSM 4
        custom_config = r'--oem 3 --psm 4 -c preserve_interword_spaces=0'
        
        for i, page in enumerate(pages):
            print(f"  - Page {i+1} 처리 중...")
            processed_img = preprocess_adaptive(page)
            
            pdf_page_bytes = pytesseract.image_to_pdf_or_hocr(processed_img, lang='kor+eng', config=custom_config, extension='pdf')
            pdf_page_reader = PdfReader(io.BytesIO(pdf_page_bytes))
            writer.add_page(pdf_page_reader.pages[0])
            
        with open(output_pdf_path, "wb") as f:
            writer.write(f)
        print(f"[실험 완료] 저장됨: {output_pdf_path}")

if __name__ == "__main__":
    src_dir = 'src'
    target_pdf = "Notes_260208_143243.pdf" 
    pdf_path = os.path.join(src_dir, target_pdf)
    
    if os.path.exists(pdf_path):
        run_resolution_experiment(pdf_path)
    else:
        print(f"File not found: {pdf_path}")
