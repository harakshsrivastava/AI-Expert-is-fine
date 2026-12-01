
import cv2
import numpy as np
import matplotlib.pyplot as plt
import os

# Define project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

input_path = os.path.join(BASE_DIR, "original_images", "example.jpg")
output_dir = os.path.join(BASE_DIR, "output_images")

os.makedirs(output_dir, exist_ok=True)

# 1. Load the original image
image = cv2.imread(input_path)

if image is None:
    raise FileNotFoundError(f"Image not found: {input_path}")

height, width = image.shape[:2]

# 2. Convert the image to grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# 3. Display the grayscale image
plt.imshow(gray, cmap="gray")
plt.title("Grayscale Image")
plt.axis("off")
plt.show()

# 4. Crop the image
# Crop the central portion of the image
crop_y1 = height // 4
crop_y2 = 3 * height // 4
crop_x1 = width // 4
crop_x2 = 3 * width // 4

cropped = image[crop_y1:crop_y2, crop_x1:crop_x2]

# 5. Rotate the image by 45 degrees
center = (width // 2, height // 2)

rotation_matrix = cv2.getRotationMatrix2D(
    center, 45, 1.0
)

rotated = cv2.warpAffine(
    image, rotation_matrix, (width, height)
)

# 6. Increase brightness by 50
brightness_matrix = np.ones(image.shape, dtype=np.uint8) * 50

brightened = cv2.add(image, brightness_matrix)

# 7. Save all transformed images
cv2.imwrite(os.path.join(output_dir, "grayscale.jpg"), gray)
cv2.imwrite(os.path.join(output_dir, "cropped.jpg"), cropped)
cv2.imwrite(os.path.join(output_dir, "rotated.jpg"), rotated)
cv2.imwrite(os.path.join(output_dir, "brightened.jpg"), brightened)

print("Image manipulation completed!")
print(f"Original dimensions: {width}x{height}")
print(f"Output directory: {output_dir}")
print("Saved: grayscale.jpg, cropped.jpg, rotated.jpg, brightened.jpg")
