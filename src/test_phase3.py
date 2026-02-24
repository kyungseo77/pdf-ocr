import os
from easyocr_to_pdf import create_searchable_pdf_with_easyocr_improved

if __name__ == "__main__":
    src_dir = 'src'
    target_pdf = "Notes_260208_143243.pdf" 
    pdf_path = os.path.join(src_dir, target_pdf)
    output_path = os.path.join('output', "Notes_260208_143243_improved_v2_test.pdf")
    
    if os.path.exists(pdf_path):
        print("Running Phase 3 test on first 3 pages (using max_pages)...")
        create_searchable_pdf_with_easyocr_improved(pdf_path, output_path, max_pages=3)
    else:
        print(f"File not found: {pdf_path}")
