
import os
import cv2
import numpy as np
import tkinter as tk

from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk


# ============================================================
# Utility functions
# ============================================================

def cv2_to_imgtk(cv_img, max_size=(420, 420)):
    """Convert an OpenCV image into a Tkinter-compatible image."""

    if len(cv_img.shape) == 2:
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_GRAY2RGB)
    else:
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)

    h, w = rgb.shape[:2]
    scale = min(max_size[0] / w, max_size[1] / h, 1)

    if scale < 1:
        new_w = int(w * scale)
        new_h = int(h * scale)
        rgb = cv2.resize(rgb, (new_w, new_h))

    return ImageTk.PhotoImage(Image.fromarray(rgb))


# ============================================================
# Main application
# ============================================================

class EdgeDetectionApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Image Edge Detection & Filtering")
        self.root.geometry("1050x700")
        self.root.minsize(850, 550)

        # Image storage
        self.original_img = None
        self.processed_img = None
        self.undo_stack = []

        # Live processing timer
        self.pending_update = None

        # Maximum undo history
        self.max_undo = 20

        # Parameter variables
        self.filter_selection = tk.StringVar(value="None")
        self.edge_selection = tk.StringVar(value="Sobel")

        self.gaussian_k = tk.IntVar(value=3)
        self.median_k = tk.IntVar(value=3)

        self.canny_low = tk.IntVar(value=50)
        self.canny_high = tk.IntVar(value=150)

        self.sobel_thresh = tk.IntVar(value=100)
        self.lap_thresh = tk.IntVar(value=100)

        # ----------------------------------------------------
        # Main control frame
        # ----------------------------------------------------

        top_frame = ttk.Frame(root, padding=10)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(
            top_frame,
            text="Load Image",
            command=self.load_image
        ).pack(side=tk.LEFT, padx=4)

        ttk.Label(top_frame, text="Filter:").pack(side=tk.LEFT, padx=4)

        ttk.OptionMenu(
            top_frame,
            self.filter_selection,
            "None",
            "None",
            "Gaussian",
            "Median"
        ).pack(side=tk.LEFT, padx=4)

        ttk.Label(top_frame, text="Edge Detection:").pack(
            side=tk.LEFT, padx=4
        )

        ttk.OptionMenu(
            top_frame,
            self.edge_selection,
            "Sobel",
            "Sobel",
            "Canny",
            "Laplacian"
        ).pack(side=tk.LEFT, padx=4)

        ttk.Button(
            top_frame,
            text="Process",
            command=self.process_image
        ).pack(side=tk.LEFT, padx=4)

        ttk.Button(
            top_frame,
            text="Undo",
            command=self.undo
        ).pack(side=tk.LEFT, padx=4)

        ttk.Button(
            top_frame,
            text="Reset",
            command=self.reset
        ).pack(side=tk.LEFT, padx=4)

        ttk.Button(
            top_frame,
            text="Save",
            command=self.save_image
        ).pack(side=tk.LEFT, padx=4)

        # ----------------------------------------------------
        # Parameter controls
        # ----------------------------------------------------

        self.param_frame = ttk.LabelFrame(
            root,
            text="Processing Parameters",
            padding=10
        )
        self.param_frame.pack(fill=tk.X, padx=10, pady=5)

        self.param_widgets = {}

        # Gaussian parameters
        gaussian_frame = ttk.Frame(self.param_frame)

        ttk.Label(
            gaussian_frame,
            text="Gaussian Kernel Size:"
        ).pack(side=tk.LEFT)

        ttk.Scale(
            gaussian_frame,
            from_=1,
            to=31,
            variable=self.gaussian_k,
            orient=tk.HORIZONTAL,
            command=lambda _: self.schedule_processing()
        ).pack(side=tk.LEFT, padx=10)

        self.gaussian_value = ttk.Label(gaussian_frame, text="3")
        self.gaussian_value.pack(side=tk.LEFT)

        self.param_widgets["Gaussian"] = gaussian_frame

        # Median parameters
        median_frame = ttk.Frame(self.param_frame)

        ttk.Label(
            median_frame,
            text="Median Kernel Size:"
        ).pack(side=tk.LEFT)

        ttk.Scale(
            median_frame,
            from_=1,
            to=31,
            variable=self.median_k,
            orient=tk.HORIZONTAL,
            command=lambda _: self.schedule_processing()
        ).pack(side=tk.LEFT, padx=10)

        self.median_value = ttk.Label(median_frame, text="3")
        self.median_value.pack(side=tk.LEFT)

        self.param_widgets["Median"] = median_frame

        # Canny parameters
        canny_frame = ttk.Frame(self.param_frame)

        ttk.Label(canny_frame, text="Low Threshold:").pack(side=tk.LEFT)

        ttk.Scale(
            canny_frame,
            from_=0,
            to=255,
            variable=self.canny_low,
            orient=tk.HORIZONTAL,
            command=lambda _: self.schedule_processing()
        ).pack(side=tk.LEFT, padx=5)

        self.canny_low_value = ttk.Label(canny_frame, text="50")
        self.canny_low_value.pack(side=tk.LEFT)

        ttk.Label(canny_frame, text="High Threshold:").pack(
            side=tk.LEFT, padx=5
        )

        ttk.Scale(
            canny_frame,
            from_=0,
            to=255,
            variable=self.canny_high,
            orient=tk.HORIZONTAL,
            command=lambda _: self.schedule_processing()
        ).pack(side=tk.LEFT, padx=5)

        self.canny_high_value = ttk.Label(canny_frame, text="150")
        self.canny_high_value.pack(side=tk.LEFT)

        self.param_widgets["Canny"] = canny_frame

        # Sobel parameters
        sobel_frame = ttk.Frame(self.param_frame)

        ttk.Label(sobel_frame, text="Sobel Threshold:").pack(side=tk.LEFT)

        ttk.Scale(
            sobel_frame,
            from_=0,
            to=255,
            variable=self.sobel_thresh,
            orient=tk.HORIZONTAL,
            command=lambda _: self.schedule_processing()
        ).pack(side=tk.LEFT, padx=10)

        self.sobel_value = ttk.Label(sobel_frame, text="100")
        self.sobel_value.pack(side=tk.LEFT)

        self.param_widgets["Sobel"] = sobel_frame

        # Laplacian parameters
        lap_frame = ttk.Frame(self.param_frame)

        ttk.Label(lap_frame, text="Laplacian Threshold:").pack(side=tk.LEFT)

        ttk.Scale(
            lap_frame,
            from_=0,
            to=255,
            variable=self.lap_thresh,
            orient=tk.HORIZONTAL,
            command=lambda _: self.schedule_processing()
        ).pack(side=tk.LEFT, padx=10)

        self.lap_value = ttk.Label(lap_frame, text="100")
        self.lap_value.pack(side=tk.LEFT)

        self.param_widgets["Laplacian"] = lap_frame

        # Hide all parameter frames initially
        for frame in self.param_widgets.values():
            frame.pack_forget()

        # ----------------------------------------------------
        # Image display
        # ----------------------------------------------------

        display_frame = ttk.Frame(root, padding=10)
        display_frame.pack(fill=tk.BOTH, expand=True)

        original_frame = ttk.LabelFrame(
            display_frame,
            text="Original Image",
            padding=5
        )
        original_frame.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True,
            padx=5
        )

        processed_frame = ttk.LabelFrame(
            display_frame,
            text="Processed Image",
            padding=5
        )
        processed_frame.pack(
            side=tk.RIGHT,
            fill=tk.BOTH,
            expand=True,
            padx=5
        )

        self.orig_label = ttk.Label(
            original_frame,
            text="No image loaded"
        )
        self.orig_label.pack(expand=True)

        self.proc_label = ttk.Label(
            processed_frame,
            text="Processed image will appear here"
        )
        self.proc_label.pack(expand=True)

        # Keep references to prevent garbage collection
        self.orig_photo = None
        self.proc_photo = None

        self.status = ttk.Label(
            root,
            text="Ready",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        # Update controls when selections change
        self.filter_selection.trace_add(
            "write", self.update_param_visibility
        )
        self.edge_selection.trace_add(
            "write", self.update_param_visibility
        )

        self.update_param_visibility()

    # ========================================================
    # Image loading
    # ========================================================

    def load_image(self):

        file_path = filedialog.askopenfilename(
            title="Select an Image",
            initialdir="images" if os.path.isdir("images") else os.getcwd(),
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"),
                ("All Files", "*.*")
            ]
        )

        if not file_path:
            return

        img = cv2.imread(file_path)

        if img is None:
            messagebox.showerror("Error", "Failed to load image.")
            return

        self.cancel_pending_update()

        self.original_img = img
        self.processed_img = None
        self.undo_stack.clear()

        self.display_image(
            img,
            self.orig_label,
            original=True
        )

        self.proc_label.config(
            image="",
            text="Processed image will appear here"
        )
        self.proc_photo = None

        self.status.config(text=f"Loaded: {os.path.basename(file_path)}")

        self.reset_parameters()

    # ========================================================
    # Image display
    # ========================================================

    def display_image(self, img, label, original=False):

        photo = cv2_to_imgtk(img)

        label.config(image=photo, text="")

        if original:
            self.orig_photo = photo
        else:
            self.proc_photo = photo

    # ========================================================
    # Parameter visibility
    # ========================================================

    def update_param_visibility(self, *args):

        for frame in self.param_widgets.values():
            frame.pack_forget()

        filter_type = self.filter_selection.get()
        edge_type = self.edge_selection.get()

        if filter_type in ("Gaussian", "Median"):
            self.param_widgets[filter_type].pack(
                side=tk.LEFT, padx=10
            )

        self.param_widgets[edge_type].pack(
            side=tk.LEFT, padx=10
        )

        self.schedule_processing()

    # ========================================================
    # Live processing
    # ========================================================

    def schedule_processing(self):

        if self.original_img is None:
            return

        self.cancel_pending_update()

        self.pending_update = self.root.after(
            150,
            self.process_image
        )

    def cancel_pending_update(self):

        if self.pending_update is not None:
            self.root.after_cancel(self.pending_update)
            self.pending_update = None

    # ========================================================
    # Image processing
    # ========================================================

    def process_image(self):

        self.pending_update = None

        if self.original_img is None:
            messagebox.showwarning(
                "Warning",
                "Load an image first."
            )
            return

        img = self.original_img.copy()

        # Apply selected filter
        filter_type = self.filter_selection.get()

        if filter_type == "Gaussian":

            k = max(1, int(self.gaussian_k.get()))
            k = k if k % 2 else k + 1

            img = cv2.GaussianBlur(
                img,
                (k, k),
                0
            )

        elif filter_type == "Median":

            k = max(1, int(self.median_k.get()))
            k = k if k % 2 else k + 1

            img = cv2.medianBlur(img, k)

        # Convert to grayscale for edge detection
        gray = cv2.cvtColor(
            img,
            cv2.COLOR_BGR2GRAY
        )

        edge_type = self.edge_selection.get()

        # Sobel
        if edge_type == "Sobel":

            grad_x = cv2.Sobel(
                gray,
                cv2.CV_64F,
                1,
                0,
                ksize=3
            )

            grad_y = cv2.Sobel(
                gray,
                cv2.CV_64F,
                0,
                1,
                ksize=3
            )

            magnitude = cv2.magnitude(
                grad_x,
                grad_y
            )

            magnitude = np.uint8(
                np.clip(magnitude, 0, 255)
            )

            _, processed = cv2.threshold(
                magnitude,
                self.sobel_thresh.get(),
                255,
                cv2.THRESH_BINARY
            )

        # Canny
        elif edge_type == "Canny":

            low = self.canny_low.get()
            high = self.canny_high.get()

            # Ensure low threshold does not exceed high
            low, high = sorted((low, high))

            processed = cv2.Canny(
                gray,
                low,
                high
            )

        # Laplacian
        elif edge_type == "Laplacian":

            lap = cv2.Laplacian(
                gray,
                cv2.CV_64F,
                ksize=3
            )

            abs_lap = cv2.convertScaleAbs(lap)

            _, processed = cv2.threshold(
                abs_lap,
                self.lap_thresh.get(),
                255,
                cv2.THRESH_BINARY
            )

        else:
            processed = gray

        # Store previous state for undo
        if self.processed_img is not None:

            if not np.array_equal(
                self.processed_img,
                processed
            ):
                self.undo_stack.append(
                    self.processed_img.copy()
                )

                if len(self.undo_stack) > self.max_undo:
                    self.undo_stack.pop(0)

        self.processed_img = processed

        self.display_image(
            processed,
            self.proc_label
        )

        # Update displayed parameter values
        self.gaussian_value.config(text=str(self.gaussian_k.get()))
        self.median_value.config(text=str(self.median_k.get()))

        self.canny_low_value.config(text=str(self.canny_low.get()))
        self.canny_high_value.config(text=str(self.canny_high.get()))

        self.sobel_value.config(text=str(self.sobel_thresh.get()))
        self.lap_value.config(text=str(self.lap_thresh.get()))

        self.status.config(
            text=f"Processed using {edge_type} + {filter_type} filter"
        )

    # ========================================================
    # Undo
    # ========================================================

    def undo(self):

        self.cancel_pending_update()

        if not self.undo_stack:
            messagebox.showinfo(
                "Undo",
                "Nothing to undo."
            )
            return

        self.processed_img = self.undo_stack.pop()

        self.display_image(
            self.processed_img,
            self.proc_label
        )

        self.status.config(text="Previous processed image restored")

    # ========================================================
    # Reset
    # ========================================================

    def reset_parameters(self):

        self.filter_selection.set("None")
        self.edge_selection.set("Sobel")

        self.gaussian_k.set(3)
        self.median_k.set(3)

        self.canny_low.set(50)
        self.canny_high.set(150)

        self.sobel_thresh.set(100)
        self.lap_thresh.set(100)

    def reset(self):

        self.cancel_pending_update()

        self.original_img = None
        self.processed_img = None
        self.undo_stack.clear()

        self.orig_label.config(
            image="",
            text="No image loaded"
        )

        self.proc_label.config(
            image="",
            text="Processed image will appear here"
        )

        self.orig_photo = None
        self.proc_photo = None

        self.reset_parameters()

        self.status.config(text="Application reset")

    # ========================================================
    # Save processed image
    # ========================================================

    def save_image(self):

        if self.processed_img is None:
            messagebox.showwarning(
                "Save",
                "There is no processed image to save."
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Processed Image",
            defaultextension=".png",
            filetypes=[
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg"),
                ("BMP Image", "*.bmp"),
                ("TIFF Image", "*.tiff")
            ]
        )

        if not file_path:
            return

        success = cv2.imwrite(
            file_path,
            self.processed_img
        )

        if success:

            messagebox.showinfo(
                "Saved",
                f"Image successfully saved:\n{file_path}"
            )

            self.status.config(
                text=f"Saved: {os.path.basename(file_path)}"
            )

        else:

            messagebox.showerror(
                "Error",
                "Failed to save the image."
            )


# ============================================================
# Application entry point
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = EdgeDetectionApp(root)

    root.mainloop()
