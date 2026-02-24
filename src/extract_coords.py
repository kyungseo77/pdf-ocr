import fitz  # PyMuPDF
import sys

def check_highlight_alignment(pdf_path, search_term):
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    # 1. Get image info to find physical dimensions
    img_list = page.get_images()
    print(f"Page rect: {page.rect}")
    print(f"Images: {img_list}")
    
    # 2. Search for the term
    text_instances = page.search_for(search_term)
    
    print(f"\nSearching for '{search_term}'...")
    if not text_instances:
        print("Term not found.")
        return
        
    for inst in text_instances:
        print(f"Match BBox (PDF coordinates): {inst}")
        
    # Let's also print out all text blocks to see the structure
    blocks = page.get_text("blocks")
    print(f"\nTotal text blocks: {len(blocks)}")
    
    for b in blocks:
        if search_term in b[4]:
            print(f"Text block containing term: {b}")

if __name__ == "__main__":
    pdf_file = sys.argv[1]
    term = sys.argv[2]
    check_highlight_alignment(pdf_file, term)
