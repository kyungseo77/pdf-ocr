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

import os
import io
import cv2
import numpy as np
from pdf2image import convert_from_path
import pytesseract
from PIL import Image, ImageEnhance
from pypdf import PdfWriter, PdfReader

# Tesseract 및 Poppler 경로 설정
TESSERACT_PATH = r'D:\tools\Tesseract-OCR\tesseract.exe'
POPPLER_PATH = r'D:\tools\poppler-25.12.0\Library\bin'

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def preprocess_image(pil_image):
    """
    이미지 개선 (4차 - Adaptive Thresholding):
    - Adaptive Thresholding: 조명 변화에 강하고 글자 획을 뚜렷하게 만듦
    - PSM 4와 조합하여 최적의 성능 발휘
    """
    # 1. OpenCV 형식 변환
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)

    # 2. 회색조 변환
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
    
    # 3. Adaptive Thresholding
    # blockSize: 11, C: 2 (Common values for document images)
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)

    return Image.fromarray(binary)

def ocr_to_searchable_pdf(pdf_path, output_dir='output', lang='kor+eng'):
    """
    4차 개선 모드: 고해상도(350 DPI) + Adaptive Thresholding + PSM 4
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    filename = os.path.splitext(os.path.basename(pdf_path))[0]
    output_pdf_path = os.path.join(output_dir, f"{filename}_improved.pdf")
    output_txt_path = os.path.join(output_dir, f"{filename}_improved_result.txt")
    
    print(f"변환 시작 (4차 개선, 350DPI + Adaptive + PSM4): {pdf_path}")
    try:
        # DPI 350: 글자를 훨씬 더 크게 렌더링하여 얇은 획 인식률 높임
        pages = convert_from_path(pdf_path, dpi=350, poppler_path=POPPLER_PATH)
    except Exception as e:
        print(f"PDF 변환 중 오류 발생: {e}")
        return
    
    # 전체 페이지 처리
    pages_to_process = pages
    page_numbers = range(1, len(pages) + 1)

    writer = PdfWriter()
    full_text = ""
    
    # Tesseract 설정: 
    # --psm 4 (Assume a single column of text of variable sizes)
    # preserve_interword_spaces=0: 불필요한 공백 제거 시도
    custom_config = r'--oem 3 --psm 4 -c preserve_interword_spaces=0'
    
    for i, page in enumerate(pages_to_process):
        real_page_num = page_numbers[i]
        print(f"{real_page_num} 페이지 분석 중...")
        try:
            # 이미지 전처리 (Adaptive Thresholding)
            processed_page = preprocess_image(page)
            
            # 1. 텍스트 추출
            text = pytesseract.image_to_string(processed_page, lang=lang, config=custom_config)
            full_text += f"--- Page {real_page_num} ---\n{text}\n\n"
            
            # 2. 검색 가능한 PDF 페이지 생성
            pdf_page_bytes = pytesseract.image_to_pdf_or_hocr(processed_page, lang=lang, config=custom_config, extension='pdf')
            pdf_page_reader = PdfReader(io.BytesIO(pdf_page_bytes))
            writer.add_page(pdf_page_reader.pages[0])
            
        except Exception as e:
            print(f"{real_page_num} 페이지 OCR 중 오류 발생: {e}")
    
    # PDF 저장
    with open(output_pdf_path, "wb") as f:
        writer.write(f)
        
    # TXT 저장
    with open(output_txt_path, 'w', encoding='utf-8') as f:
        f.write(full_text)
        
    print(f"4차 개선(최종) OCR 완료!")
    print(f"- PDF 결과: {output_pdf_path}")
    print(f"- 텍스트 결과: {output_txt_path}")

if __name__ == "__main__":
    src_dir = 'src'
    pdf_files = [f for f in os.listdir(src_dir) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        print(f"'{src_dir}' 폴더에 PDF 파일이 없습니다.")
    else:
        for pdf_file in pdf_files:
            target_path = os.path.join(src_dir, pdf_file)
            ocr_to_searchable_pdf(target_path)




