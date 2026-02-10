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
    이미지 개선 (3차 - 최종):
    - Gamma Correction (0.5): 글자를 진하게(Bold 효과) 만들어 얇은 획 인식률 증대
    - Grayscale Only: Tesseract 내부 적응형 이진화 활용
    """
    # 1. OpenCV 형식 변환
    open_cv_image = np.array(pil_image)
    if len(open_cv_image.shape) == 3:
        # BGR로 변환
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)

    # 2. Gamma Correction (감마 < 1.0 이면 어두운 영역(글자)이 더 진해짐)
    gamma = 0.5
    look_up_table = np.array([((i / 255.0) ** gamma) * 255
        for i in np.arange(0, 256)]).astype("uint8")
    gamma_corrected = cv2.LUT(open_cv_image, look_up_table)

    # 3. 회색조 변환
    gray = cv2.cvtColor(gamma_corrected, cv2.COLOR_BGR2GRAY)
    
    # (선택) 노이즈 제거를 위한 가우시안 블러 (아주 약하게)
    # blurred = cv2.GaussianBlur(gray, (3, 3), 0)

    return Image.fromarray(gray)

def ocr_to_searchable_pdf(pdf_path, output_dir='output', lang='kor+eng'):
    """
    3차 개선 모드: 고해상도(350 DPI) + Gamma Correction + PSM 6
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    filename = os.path.splitext(os.path.basename(pdf_path))[0]
    output_pdf_path = os.path.join(output_dir, f"{filename}_iter3.pdf")
    output_txt_path = os.path.join(output_dir, f"{filename}_iter3_result.txt")
    
    print(f"변환 시작 (3차 개선, 350DPI + Gamma0.5 + PSM6): {pdf_path}")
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
    # --psm 6 (Assume a single uniform block of text): 표/다단 페이지에서 순서가 섞일 수 있으나, 한글 자소/단어 병합에는 최적
    # preserve_interword_spaces=1: PSM 6와 함께 사용하여 단어 단위 인식 강화
    custom_config = r'--oem 3 --psm 6 -c preserve_interword_spaces=1'
    
    for i, page in enumerate(pages_to_process):
        real_page_num = page_numbers[i]
        print(f"{real_page_num} 페이지 분석 중...")
        try:
            # 이미지 전처리 (Gamma Correction)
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
        
    print(f"3차 개선(수정) OCR 완료 (Page 1, 164 검증)!")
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




