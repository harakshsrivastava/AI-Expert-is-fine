
import cv2
import numpy as np
import os
import re

# Image and save paths
image_path = "img.png"
IMAGE_DIR = "images"

# Create images folder if it doesn't exist
os.makedirs(IMAGE_DIR, exist_ok=True)


def apply_color_filter(image, red, green, blue):
    filtered_image = image.copy()

    # OpenCV uses BGR channel order
    filtered_image[:, :, 2] = cv2.add(
        filtered_image[:, :, 2], red
    )

    filtered_image[:, :, 1] = cv2.add(
        filtered_image[:, :, 1], green
    )

    filtered_image[:, :, 0] = cv2.add(
        filtered_image[:, :, 0], blue
    )

    return filtered_image


# Load image
image = cv2.imread(image_path)

if image is None:
    print("Error: Image not found!")
    exit()

# Initial channel intensities
red_intensity = 0
green_intensity = 0
blue_intensity = 0


# Display controls
print("\nReal-Time Color Filter Application")
print("-----------------------------------")
print("r - Red Tint")
print("g - Green Tint")
print("b - Blue Tint")
print("i - Increase Red Intensity")
print("d - Decrease Blue Intensity")
print("UP ARROW - Increase Green Intensity")
print("DOWN ARROW - Decrease Red Intensity")
print("s - Save Image")
print("q - Quit")
print("-----------------------------------")


while True:

    # Apply current color adjustments
    filtered_image = apply_color_filter(
        image,
        red_intensity,
        green_intensity,
        blue_intensity
    )

    # Display processed image
    cv2.imshow("Real-Time Color Filter", filtered_image)

    # Read keyboard input
    key = cv2.waitKeyEx(30)

    if key == -1:
        continue

    normal_key = key & 0xFF

    # Red tint
    if normal_key == ord('r'):
        red_intensity = 100
        green_intensity = 0
        blue_intensity = 0
        print("Red tint applied")

    # Green tint
    elif normal_key == ord('g'):
        red_intensity = 0
        green_intensity = 100
        blue_intensity = 0
        print("Green tint applied")

    # Blue tint
    elif normal_key == ord('b'):
        red_intensity = 0
        green_intensity = 0
        blue_intensity = 100
        print("Blue tint applied")

    # Increase red intensity
    elif normal_key == ord('i'):
        red_intensity = min(red_intensity + 25, 255)
        print("Red intensity:", red_intensity)

    # Decrease blue intensity
    elif normal_key == ord('d'):
        blue_intensity = max(blue_intensity - 25, -255)
        print("Blue intensity:", blue_intensity)

    # Increase green intensity (Windows arrow key)
    elif key == 2490368:
        green_intensity = min(green_intensity + 25, 255)
        print("Green intensity:", green_intensity)

    # Decrease red intensity (Windows arrow key)
    elif key == 2621440:
        red_intensity = max(red_intensity - 25, -255)
        print("Red intensity:", red_intensity)

    # Save processed image
    elif normal_key == ord('s'):

        print("\nSave Processed Image")

        filename = input("Enter a filename: ").strip()

        # Remove invalid filename characters
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        filename = filename.strip(" .")

        if filename:

            if not filename.lower().endswith((".png", ".jpg", ".jpeg")):
                filename += ".png"

            save_path = os.path.join(IMAGE_DIR, filename)

            success = cv2.imwrite(save_path, filtered_image)

            if success:
                print("Successfully saved:", save_path)
            else:
                print("Error: Could not save image!")

        else:
            print("Invalid filename!")

    # Quit
    elif normal_key == ord('q'):
        print("Exiting application...")
        break

    else:
        print("Invalid key!")


# Close OpenCV windows
cv2.destroyAllWindows()
