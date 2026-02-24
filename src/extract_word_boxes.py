import fitz
import sys

def check_alignment(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    # Extract words with their bounding boxes
    words = page.get_text("words")
    
    # Look for our known words to compare extracted BBox vs drawn BBox
    print("Extracted Word BBoxes (PyMuPDF):")
    for w in words:
        if "채권" in w[4]:
            print(f"Text: '{w[4]}', BBox: {w[:4]}")

if __name__ == "__main__":
    check_alignment("output/Notes_260208_143243_debug.pdf")
