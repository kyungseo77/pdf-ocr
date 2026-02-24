import os
import re
from pypdf import PdfReader

def count_korean_chars(text):
    return len(re.findall(r'[가-힣]', text))

def analyze_results(output_dir='output_experiment'):
    if not os.path.exists(output_dir):
        print(f"Directory not found: {output_dir}")
        return

    results = []
    
    for filename in os.listdir(output_dir):
        if filename.endswith(".pdf"):
            filepath = os.path.join(output_dir, filename)
            try:
                reader = PdfReader(filepath)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
                
                korean_count = count_korean_chars(text)
                total_length = len(text)
                snippet = text[:50].replace('\n', ' ')
                results.append((filename, korean_count, total_length, snippet))
            except Exception as e:
                print(f"Error reading {filename}: {e}")

    # Sort by Korean character count (descending)
    results.sort(key=lambda x: x[1], reverse=True)
    
    print(f"{'Filename':<40} | {'Korean Chars':<15} | {'Snippet':<50}")
    print("-" * 110)
    for filename, k_count, t_len, snippet in results:
        print(f"{filename:<40} | {k_count:<15} | {snippet:<50}")

import sys

if __name__ == "__main__":
    directory = sys.argv[1] if len(sys.argv) > 1 else 'output_experiment'
    print(f"Scanning directory: {directory}")
    analyze_results(directory)
