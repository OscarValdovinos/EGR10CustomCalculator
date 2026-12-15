import dxcam # dxcam is used to capture the screen on Windows
import pytesseract # pytesseract is used to perform OCR (Optical Character Recognition) on images
import cv2 # cv2 is used to display and crop the captured image
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe' # path to the Tesseract OCR executable



# clippy is the screen capture object created using dxcam
clippy = dxcam.create()



# Perform OCR on the cropped image with different page segmentation modes (psm)
# psm 6: Single uniform block of text
# psm 7: Treat the image as a single text line
# psm 8: Treat the image as a single word
# psm 9: Treat the image as a single character
# psm 10: Treat the image as a single digit
# psm 11: Scattered text, no particular order
whitelist='0123456789+-x*().,%/'



 # Capture the screen and perform OCR to extract numbers
print("Ready to capture numbers from the screen")
def capture_numbers():
    print("Capturing numbers from the screen...")
    image = clippy.grab()
    Capture = cv2.selectROI("Captured Image", image, showCrosshair=False, fromCenter=False)
    cv2.destroyAllWindows() # Close the ROI selection window after the user has selected the region of interest
    print("Numbers selected", Capture)
    x, y, w, h = Capture
    Dacut = image[y:y+h, x:x+w]
    if Dacut.size == 0:
        print("There was nothing selected,try again.")
        return None
    Dacut_text = pytesseract.image_to_string(Dacut, config=f'--psm 6 -c tessedit_char_whitelist={whitelist}')
    Dacut_text = Dacut_text.strip() # Perform OCR on the cropped image using Tesseract with psm 6 and a whitelist of allowed characters, then strip any leading/trailing whitespace
    Dacut_text = Dacut_text.rstrip(",") # Remove trailing punctuation and spaces from the OCR result
    print("OCR Text from Dacut with psm 6:", Dacut_text)
    return Dacut_text



# main guard to ensure the code below only runs when the script is executed directly
if __name__ == "__main__":
    while True:
        input("Press Enter to capture numbers from the screen") # Wait for user input to start the screen capture process
        numbers = capture_numbers() # Capture numbers from the screen using the capture_numbers function
        print("Captured Numbers:", numbers) # Print the captured numbers extracted from the screen using OCR
