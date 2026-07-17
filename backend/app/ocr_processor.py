import pytesseract
from PIL import Image
import io
import os

# Tesseract path set karo
if os.name == 'nt':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_text_from_image(image_bytes: bytes) -> str:
    try:
        # Image ko open karo
        image = Image.open(io.BytesIO(image_bytes))
        
        # Image ko pre-process karo (better OCR ke liye)
        image = image.convert('L')  # Grayscale mein convert
        
        # Text extract karo
        text = pytesseract.image_to_string(image, lang='eng', config='--psm 6')
        
        # Agar English nahi milta toh Urdu try karo
        if not text.strip():
            text = pytesseract.image_to_string(image, lang='urd', config='--psm 6')
        
        # Agar Urdu nahi milta toh Roman Urdu try karo (default)
        if not text.strip():
            text = pytesseract.image_to_string(image, lang='eng', config='--psm 3')
        
        return text.strip()
    except Exception as e:
        print(f"OCR Error: {e}")
        return ""