import cv2
import pytesseract
import sys
import os

# Set Tesseract path based on platform
if sys.platform == "win32":
    pytesseract.pytesseract.tesseract_cmd = "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
elif sys.platform == "darwin":  # macOS
    # Common paths for Tesseract on macOS (installed via Homebrew)
    possible_paths = [
        "/usr/local/bin/tesseract",
        "/opt/homebrew/bin/tesseract",
        "/usr/bin/tesseract"
    ]
    for path in possible_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            break
    else:
        print("Tesseract not found. Please install it using: brew install tesseract")
elif sys.platform.startswith("linux"):
    # Linux usually has tesseract in PATH
    pass


def OCR():
    # Check if tesseract is properly configured
    try:
        # Test if tesseract is accessible
        pytesseract.get_tesseract_version()
    except Exception as e:
        print(f"Tesseract OCR not found or not properly configured: {e}")
        print("Please install Tesseract:")
        print("macOS: brew install tesseract")
        print("Ubuntu: sudo apt install tesseract-ocr")
        print("Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
        return
    
    frameWidth = 640         # CAMERA RESOLUTION
    frameHeight = 480
    brightness = 180

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
        
    cap.set(3, frameWidth)
    cap.set(4, frameHeight)
    cap.set(10, brightness)


    # forlive video testing
    while True:
        success, img = cap.read()
        if not success:
            print("Failed to read from camera")
            break
            
        imgT = img.copy()
        textRecongized = pytesseract.image_to_string(img, lang='eng')
        textRecongized = textRecongized.replace("\n\x0c", "").strip()
        print(textRecongized)
        
        # Fix text positioning - use proper coordinates within image bounds
        if textRecongized:  # Only display text if something was recognized
            imgT = cv2.putText(imgT, textRecongized, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2, cv2.LINE_AA)
        
        cv2.imshow("Image", imgT)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):    
            break
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()