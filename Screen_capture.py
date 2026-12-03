import dxcam
print("Ready to capture ")
clippy = dxcam.create()
image = clippy.grab()
print(image.shape)
print( "clipped")
print(clippy)
print("clip complete")