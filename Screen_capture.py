import dxcam
# dxcam is used to capture the screen on Windows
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