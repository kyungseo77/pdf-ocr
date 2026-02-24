import os
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

FONT_PATH = r'C:\Windows\Fonts\malgun.ttf'
FONT_NAME = 'MalgunGothic'

def create_mini_test():
    output_path = "output/mini_test.pdf"
    
    pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))
    
    c = canvas.Canvas(output_path, pagesize=(500, 500))
    
    test_text = "채권"
    
    # Let's draw it visibly first to see where it lands compared to where we tell it to go
    c.setFont(FONT_NAME, 20)
    
    # Draw reference box at (100, 100) width 50, height 20
    # In reportlab, Y=0 is bottom
    c.rect(100, 100, 50, 20, stroke=1, fill=0)
    
    t = c.beginText()
    t.setTextOrigin(100, 100) # Baseline at Y=100
    t.textLine(test_text)
    c.drawText(t)
    
    # Draw another with scale
    c.rect(100, 200, 100, 20, stroke=1, fill=0)
    t2 = c.beginText()
    t2.setFont(FONT_NAME, 20)
    
    real_w = c.stringWidth(test_text, FONT_NAME, 20)
    scale = (100 / real_w) * 100
    t2.setHorizScale(scale)
    
    t2.setTextOrigin(100, 200)
    t2.textLine(test_text)
    c.drawText(t2)
    
    c.showPage()
    c.save()
    print("Done")

if __name__ == "__main__":
    create_mini_test()
