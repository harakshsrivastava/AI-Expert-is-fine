
import cv2
import os

# Get project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Define image paths
input_path = os.path.join(BASE_DIR, "original_images", "example.jpg")
output_path = os.path.join(BASE_DIR, "output_images", "annotated.jpg")

# Load image
image = cv2.imread(input_path)

if image is None:
    raise FileNotFoundError(f"Could not load image: {input_path}")

# Get image dimensions
height, width = image.shape[:2]

# Define annotation positions
center_y = height // 2
margin = 20

left_point = (margin, center_y)
right_point = (width - margin, center_y)

# Draw bi-directional arrows
cv2.arrowedLine(
    image, left_point, right_point,
    (0, 255, 0), 3, tipLength=0.03
)

cv2.arrowedLine(
    image, right_point, left_point,
    (0, 255, 0), 3, tipLength=0.03
)

# Create width label
label = f"Width: {width} pixels"

# Calculate text position dynamically
font = cv2.FONT_HERSHEY_SIMPLEX
font_scale = 0.8
thickness = 2

text_size = cv2.getTextSize(
    label, font, font_scale, thickness
)[0]

text_x = (width - text_size[0]) // 2
text_y = center_y - 20

# Add text annotation
cv2.putText(
    image, label, (text_x, text_y),
    font, font_scale, (0, 0, 255),
    thickness, cv2.LINE_AA
)

# Save annotated image
os.makedirs(os.path.dirname(output_path), exist_ok=True)
cv2.imwrite(output_path, image)

print(f"Image width: {width} pixels")
print(f"Saved annotated image: {output_path}")
