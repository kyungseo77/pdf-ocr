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

def preprocess_baseline(pil_image):
    """
    기존 방식: Gamma Correction (0.5) + Grayscale
    """
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)

    gamma = 0.5
    look_up_table = np.array([((i / 255.0) ** gamma) * 255
        for i in np.arange(0, 256)]).astype("uint8")
    gamma_corrected = cv2.LUT(open_cv_image, look_up_table)
    
    gray = cv2.cvtColor(gamma_corrected, cv2.COLOR_BGR2GRAY)
    return Image.fromarray(gray)

def preprocess_adaptive(pil_image):
    """
    Adaptive Thresholding: 조명 변화에 강한 이진화 적용
    """
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)
    
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
    
    # Adaptive Thresholding applied
    # blockSize: 11, C: 2 (Common values)
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)
    
    return Image.fromarray(binary)

def preprocess_sharpen(pil_image):
    """
    Sharpening + Adaptive Thresholding
    """
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)
        
    # Sharpen kernel
    kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
    sharpened = cv2.filter2D(open_cv_image, -1, kernel)
    
    gray = cv2.cvtColor(sharpened, cv2.COLOR_BGR2GRAY)
    
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)
    return Image.fromarray(binary)

    return Image.fromarray(binary)

def preprocess_dilate(pil_image):
    """
    Adaptive Thresholding + Horizontal Dilation (Merge characters)
    """
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)
    
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)
                                   
    # Horizontal dilation to connect characters
    # Inverted because text is black on white (wait, adaptive threshold usually returns white on black or black on white?
    # adaptiveThreshold with THRESH_BINARY gives WHITE text on BLACK background if src>thresh? No.
    # It gives MAXVAL(255) where src > T(x,y). 
    # Usually paper is bright, text is dark. So text becomes 0 (black), background 255 (white) IF THRESH_BINARY.
    # If text is black (0), and we want to dilate (make bigger), we need to ERODE (if we consider white as foreground).
    # But in OpenCV `dilate` expands the WHITE regions.
    # Text is BLACK. Background is WHITE.
    # So `dilate` will expand WHITE background, making text THINNER.
    # We want to make text FATTER. So we need `erode`.
    
    kernel = np.ones((1, 2), np.uint8) # 1px high, 3px wide? Let's try 2 first. 
    # If using dilate/erode, we must clarify FG/BG.
    # Let's verify: default text is black.
    
    eroded = cv2.erode(binary, kernel, iterations=1)
    
    return Image.fromarray(eroded)

    return Image.fromarray(eroded)

def preprocess_erode_aggressive(pil_image):
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)
    # Aggressive erosion to make text very fat
    kernel = np.ones((1, 3), np.uint8) 
    eroded = cv2.erode(binary, kernel, iterations=2)
    return Image.fromarray(eroded)

def preprocess_resize_half(pil_image):
    open_cv_image = np.array(pil_image)
    # Downscale by 0.5 to reduce gap size
    height, width = open_cv_image.shape[:2]
    resized = cv2.resize(open_cv_image, (width // 2, height // 2), interpolation=cv2.INTER_AREA)
    
    if len(resized.shape) == 3:
        resized = cv2.cvtColor(resized, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)
    return Image.fromarray(binary)

def run_experiment(pdf_path, output_dir='output_experiment', max_pages=3):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    filename_base = os.path.splitext(os.path.basename(pdf_path))[0]
    
    print(f"PDF 로딩 중 (최대 {max_pages} 페이지): {pdf_path}")
    try:
        pages = convert_from_path(pdf_path, dpi=350, poppler_path=POPPLER_PATH, first_page=1, last_page=max_pages)
    except Exception as e:
        print(f"PDF 변환 실패: {e}")
        return

    # 실험 조건 정의
    experiments = [
        ("adaptive_psm4_nospace", preprocess_adaptive, 4, '0'),
        ("aggressive_psm4", preprocess_erode_aggressive, 4, '0'),
        ("resize_psm4", preprocess_resize_half, 4, '0'),
    ]
    
    for name, preprocess_func, psm, spacer in experiments:
        print(f"\n[실험 시작] {name} (PSM: {psm}, Spacer: {spacer})")
        
        output_pdf_path = os.path.join(output_dir, f"{filename_base}_{name}.pdf")
        writer = PdfWriter()
        
        custom_config = f'--oem 3 --psm {psm} -c preserve_interword_spaces={spacer}'
        
        for i, page in enumerate(pages):
            print(f"  - Page {i+1} 처리 중...")
            processed_img = preprocess_func(page)
            
            # PDF 페이지 생성
            pdf_page_bytes = pytesseract.image_to_pdf_or_hocr(processed_img, lang='kor+eng', config=custom_config, extension='pdf')
            pdf_page_reader = PdfReader(io.BytesIO(pdf_page_bytes))
            writer.add_page(pdf_page_reader.pages[0])
            
        with open(output_pdf_path, "wb") as f:
            writer.write(f)
        print(f"[실험 완료] 저장됨: {output_pdf_path}")

if __name__ == "__main__":
    src_dir = 'src'
    # 특정 파일 지정
    target_pdf = "Notes_260208_143243.pdf" 
    pdf_path = os.path.join(src_dir, target_pdf)
    
    if os.path.exists(pdf_path):
        run_experiment(pdf_path)
    else:
        print(f"파일을 찾을 수 없습니다: {pdf_path}")
