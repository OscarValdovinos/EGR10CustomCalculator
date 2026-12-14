import dxcam # dxcam is used to capture the screen on Windows
import pytesseract # pytesseract is used to perform OCR (Optical Character Recognition) on images
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe' # path to the Tesseract OCR executable



print("Ready to capture ")
# clippy is the screen capture object created using dxcam
clippy = dxcam.create()
image = clippy.grab()
print(image.shape)
print( "Clipped")
print(clippy)
print("Clip complete")
import cv2
# cv2 is used to display and crop the captured image
cv2.imshow("Captured Image", image)
cv2.waitKey(0)
cv2.destroyAllWindows()
# Capture is the region of interest selected by the user on the captured image
Capture = cv2.selectROI("Captured Image", image, showCrosshair=False, fromCenter=False)
print("Numbers selected", Capture)
cv2.destroyAllWindows()
x, y, w, h = Capture
# Dacut is the cropped image containing POI (Point of Interest) selected by the user
Dacut = image[y:y+h, x:x+w]
cv2.imshow("Dacut ready", Dacut)
cv2.waitKey(0)
cv2.destroyAllWindows()
Dacut_text = pytesseract.image_to_string(Dacut)
print("OCR Text from Dacut:", Dacut_text)


# Perform OCR on the cropped image with different page segmentation modes (psm)
# psm 6: Single uniform block of text
# psm 7: Treat the image as a single text line
# psm 8: Treat the image as a single word
# psm 9: Treat the image as a single character
# psm 10: Treat the image as a single digit
# psm 11: Scattered text, no particular order
for psm in range(6, 12):
    whitelist='0123456789+-x*().,/'
    Dacut_text = pytesseract.image_to_string(Dacut, config=f'--psm {psm} -c tessedit_char_whitelist={whitelist}')

    print(f"OCR Text from Dacut with psm {psm}:", Dacut_text)
