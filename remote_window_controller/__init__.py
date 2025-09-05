#!/usr/bin/env python3
"""
Remote Window Controller Application

This application allows users to:
1. Select a window from a list of available windows
2. Maximize the selected window with F11
3. Capture screenshots and send forward arrow key presses
4. Compare images to detect changes
5. Continue the loop until no changes are detected
"""

import os
import time
import json
import pygetwindow as gw
import pyautogui
from PIL import Image
import cv2
import numpy as np
from typing import List, Tuple, Optional
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class WindowController:
    """Main class for controlling windows and capturing screenshots."""
    
    def __init__(self):
        self.output_directory = ""
        self.delay = 1.0  # Default delay in seconds
        self.current_window = None
        self.capture_count = 0
        
        # Disable pyautogui failsafe for smoother operation
        pyautogui.FAILSAFE = False
        
    def get_available_windows(self) -> List[Tuple[str, str]]:
        """
        Get a list of available windows.
        Returns a list of tuples (window_title, window_handle_info)
        """
        windows = []
        try:
            all_windows = gw.getAllWindows()
            for window in all_windows:
                if window.title.strip():  # Only include windows with titles
                    windows.append((window.title, str(window._hWnd)))
        except Exception as e:
            print(f"Error getting windows: {e}")
        return windows
    
    def select_window(self, window_title: str) -> bool:
        """
        Select and activate a window by title.
        Returns True if successful, False otherwise.
        """
        try:
            windows = gw.getWindowsWithTitle(window_title)
            if windows:
                self.current_window = windows[0]
                self.current_window.activate()
                time.sleep(0.5)  # Wait for window to activate
                return True
            return False
        except Exception as e:
            print(f"Error selecting window: {e}")
            return False
    
    def maximize_window(self) -> bool:
        """
        Maximize the current window using F11 key.
        Returns True if successful, False otherwise.
        """
        try:
            if self.current_window:
                # Ensure window is active and visible
                self.current_window.activate()
                time.sleep(0.5)  # Wait for activation
                
                # Bring window to front
                #self.current_window.minimize()
                #time.sleep(0.2)
                #self.current_window.restore()
                #time.sleep(0.3)
                
                # Press F11 to maximize/fullscreen
                pyautogui.press('f11')
                time.sleep(5.0)  # Wait for fullscreen transition
                
                # Ensure window is still active after fullscreen
                self.current_window.activate()
                time.sleep(0.5)
                
                return True
            return False
        except Exception as e:
            print(f"Error maximizing window: {e}")
            return False
    
    def exit_fullscreen(self) -> bool:
        """
        Exit fullscreen mode using F11 key.
        Returns True if successful, False otherwise.
        """
        try:
            if self.current_window:
                pyautogui.press('f11')
                time.sleep(0.5)  # Wait for fullscreen exit
                return True
            return False
        except Exception as e:
            print(f"Error exiting fullscreen: {e}")
            return False
    
    def capture_screenshot(self, filename: str) -> bool:
        """
        Capture a screenshot of the current window using multiple methods.
        Returns True if successful, False otherwise.
        """
        try:
            if not self.current_window:
                return False
            
            # Method 1: Try capturing the entire screen first (most reliable for fullscreen)
            try:
                print("Attempting full screen capture...")
                screenshot = pyautogui.screenshot()
                filepath = os.path.join(self.output_directory, filename)
                screenshot.save(filepath)
                print(f"Screenshot saved: {filepath}")
                return True
            except Exception as e:
                print(f"Full screen capture failed: {e}")
            
            # Method 2: Try window-specific capture with adjusted coordinates
            try:
                print("Attempting window-specific capture...")
                # Get window coordinates
                left, top, width, height = self.current_window.left, self.current_window.top, self.current_window.width, self.current_window.height
                
                # Adjust for potential DPI scaling issues
                import tkinter as tk
                root = tk.Tk()
                dpi_scale = root.winfo_fpixels('1i') / 96.0  # Windows default DPI is 96
                root.destroy()
                
                # Scale coordinates if needed
                if dpi_scale != 1.0:
                    left = int(left * dpi_scale)
                    top = int(top * dpi_scale)
                    width = int(width * dpi_scale)
                    height = int(height * dpi_scale)
                
                print(f"Window coordinates: left={left}, top={top}, width={width}, height={height}")
                
                # Capture screenshot with region
                screenshot = pyautogui.screenshot(region=(left, top, width, height))
                
                # Save the image
                filepath = os.path.join(self.output_directory, filename)
                screenshot.save(filepath)
                print(f"Window screenshot saved: {filepath}")
                return True
            except Exception as e:
                print(f"Window-specific capture failed: {e}")
            
            # Method 3: Fallback to full screen capture with different approach
            try:
                print("Attempting fallback full screen capture...")
                # Use PIL directly for full screen capture
                from PIL import ImageGrab
                screenshot = ImageGrab.grab()
                filepath = os.path.join(self.output_directory, filename)
                screenshot.save(filepath)
                print(f"Fallback screenshot saved: {filepath}")
                return True
            except Exception as e:
                print(f"Fallback capture failed: {e}")
            
            return False
            
        except Exception as e:
            print(f"Error capturing screenshot: {e}")
            return False
    
    def send_forward_key(self) -> bool:
        """
        Send a forward arrow key press.
        Returns True if successful, False otherwise.
        """
        try:
            pyautogui.press('right')
            return True
        except Exception as e:
            print(f"Error sending forward key: {e}")
            return False
    
    def compare_images(self, image1_path: str, image2_path: str, threshold: float = 0.95) -> bool:
        """
        Compare two images to determine if they are different.
        Returns True if images are different, False if they are the same.
        
        Args:
            image1_path: Path to the first image
            image2_path: Path to the second image
            threshold: Similarity threshold (0.0 to 1.0, higher means more similar)
        """
        try:
            # Load images
            img1 = cv2.imread(image1_path)
            img2 = cv2.imread(image2_path)
            
            if img1 is None or img2 is None:
                return True  # If we can't load one of the images, consider them different
            
            # Resize images to the same size if they're different
            if img1.shape != img2.shape:
                img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))
            
            # Convert to grayscale
            gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
            
            # Calculate structural similarity
            from skimage.metrics import structural_similarity as ssim
            similarity = ssim(gray1, gray2)
            
            return similarity < threshold
            
        except Exception as e:
            print(f"Error comparing images: {e}")
            return True  # If comparison fails, consider images different
    
    def test_screenshot_capability(self) -> bool:
        """
        Test if screenshot capture is working properly.
        Returns True if successful, False otherwise.
        """
        print("Testing screenshot capability...")
        test_file = "test_screenshot.png"
        
        if self.capture_screenshot(test_file):
            # Check if the image is not completely black
            try:
                from PIL import Image
                test_path = os.path.join(self.output_directory, test_file)
                img = Image.open(test_path)
                
                # Convert to grayscale and check for non-black pixels
                gray = img.convert('L')
                pixels = list(gray.getdata())
                non_black_pixels = sum(1 for p in pixels if p > 10)  # Threshold for "not black"
                total_pixels = len(pixels)
                
                if non_black_pixels > total_pixels * 0.01:  # At least 1% non-black pixels
                    print("✅ Screenshot test passed - image contains content")
                    return True
                else:
                    print("❌ Screenshot test failed - image appears to be black/empty")
                    return False
            except Exception as e:
                print(f"Error analyzing test screenshot: {e}")
                return False
        else:
            print("❌ Screenshot test failed - could not capture image")
            return False

    def perform_4x_verification(self, current_image_path: str, prev_image_path: str) -> bool:
        """
        Perform 4x verification for the first 10 captures.
        Advances 4 times and captures each attempt.
        If any attempt shows different content, returns False (continue loop).
        If all 4 attempts are identical, returns True (end loop).
        Duplicates are renamed with _DUP suffix.
        """
        print("Starting 4x verification process...")
        
        verification_images = []
        reference_image = current_image_path
        
        for attempt in range(1, 5):  # 4 attempts
            print(f"4x verification attempt {attempt}/4...")
            
            # Send forward key
            if not self.send_forward_key():
                print(f"Failed to send forward key on attempt {attempt}")
                return False
            
            # Wait for delay
            time.sleep(self.delay)
            
            # Capture verification screenshot
            self.capture_count += 1
            verification_path = os.path.join(self.output_directory, f"capture_{self.capture_count:04d}.png")
            if not self.capture_screenshot(f"capture_{self.capture_count:04d}.png"):
                print(f"Failed to capture verification screenshot on attempt {attempt}")
                return False
            
            print(f"Captured verification attempt {attempt}: {verification_path}")
            verification_images.append(verification_path)
            
            # Compare with reference image
            if self.compare_images(reference_image, verification_path):
                print(f"✅ Attempt {attempt}: Content is different from reference - continuing loop")
                # This means we found different content, so we should continue the main loop
                return False
            else:
                print(f"❌ Attempt {attempt}: Content is identical to reference")
        
        # If we get here, all 4 attempts were identical
        print("All 4 verification attempts were identical - marking duplicates and ending loop")
        
        # Rename the 4 verification images as duplicates
        for i, verification_path in enumerate(verification_images):
            dup_path = os.path.join(self.output_directory, f"capture_{self.capture_count - 3 + i:04d}_DUP.png")
            try:
                os.rename(verification_path, dup_path)
                print(f"Renamed duplicate: {dup_path}")
            except Exception as e:
                print(f"Could not rename duplicate {verification_path}: {e}")
        
        # Save the ending image
        ending_image_path = os.path.join(self.output_directory, f"capture_{self.capture_count:04d}_ENDING.png")
        try:
            from PIL import Image
            img = Image.open(reference_image)
            img.save(ending_image_path)
            print(f"Saved ending image: {ending_image_path}")
        except Exception as e:
            print(f"Could not save ending image: {e}")
        
        return True

    def find_last_ending_file(self) -> int:
        """
        Scan the output directory for existing _ENDING files and return the highest capture count.
        Returns the next capture count to use, or 0 if no previous runs found.
        """
        try:
            if not os.path.exists(self.output_directory):
                return 0
            
            ending_files = []
            for filename in os.listdir(self.output_directory):
                if filename.endswith('_ENDING.png') and filename.startswith('capture_'):
                    # Extract the capture number from filename like "capture_0005_ENDING.png"
                    try:
                        capture_num = int(filename.split('_')[1])
                        ending_files.append(capture_num)
                    except (ValueError, IndexError):
                        continue
            
            if ending_files:
                last_count = max(ending_files)
                print(f"Found previous run ending at capture_{last_count:04d}_ENDING.png")
                print(f"Resuming from capture_{last_count + 1:04d}.png")
                return last_count + 1
            else:
                print("No previous runs found, starting from capture_0000.png")
                return 0
                
        except Exception as e:
            print(f"Error scanning for previous runs: {e}")
            return 0

    def run_window_control_loop(self) -> bool:
        """
        Main control loop for the selected window.
        Returns True if completed successfully, False otherwise.
        """
        if not self.current_window:
            return False
        
        print(f"Starting control loop for window: {self.current_window.title}")
        
        # Check for previous runs and determine starting capture count
        self.capture_count = self.find_last_ending_file()
        
        # Maximize the window
        if not self.maximize_window():
            print("Failed to maximize window")
            return False
        
        # Test screenshot capability before starting
        if not self.test_screenshot_capability():
            print("⚠️  Screenshot test failed, but continuing anyway...")
            print("   You may get black screenshots. Try running as administrator or check display settings.")
        
        # Capture initial screenshot
        prev_image_path = os.path.join(self.output_directory, f"capture_{self.capture_count:04d}.png")
        if not self.capture_screenshot(f"capture_{self.capture_count:04d}.png"):
            print("Failed to capture initial screenshot")
            self.exit_fullscreen()
            return False
        
        print(f"Captured initial screenshot: {prev_image_path}")
        
        while True:
            # Send forward key
            if not self.send_forward_key():
                print("Failed to send forward key")
                break
            
            # Wait for the configured delay
            time.sleep(self.delay)
            
            # Capture new screenshot
            self.capture_count += 1
            current_image_path = os.path.join(self.output_directory, f"capture_{self.capture_count:04d}.png")
            if not self.capture_screenshot(f"capture_{self.capture_count:04d}.png"):
                print("Failed to capture screenshot")
                break
            
            print(f"Captured screenshot: {current_image_path}")
            
            # Compare images
            if not self.compare_images(prev_image_path, current_image_path):
                print("Images appear to be the same - checking if we need 4x verification...")
                
                # For first 10 captures, use 4x verification process
                if self.capture_count <= 10:
                    print(f"First 10 captures: performing 4x verification (capture {self.capture_count})...")
                    
                    # Perform 4x verification
                    verification_success = self.perform_4x_verification(current_image_path, prev_image_path)
                    
                    if verification_success:
                        print("✅ 4x verification confirmed - all 4 attempts were identical, ending control loop")
                        break
                    else:
                        print("❌ 4x verification found differences - continuing loop")
                        # Update to the last successful capture and continue
                        prev_image_path = current_image_path
                        continue
                else:
                    # For captures after the first 10, use single verification
                    print("Performing single verification step...")
                    
                    # Verification: Try one more forward key and capture to confirm it's actually the end
                    print("Sending one more forward key for verification...")
                    if not self.send_forward_key():
                        print("Failed to send verification forward key")
                        break
                    
                    # Wait for the delay
                    time.sleep(self.delay)
                    
                    # Capture verification screenshot
                    self.capture_count += 1
                    verification_image_path = os.path.join(self.output_directory, f"capture_{self.capture_count:04d}_VERIFICATION.png")
                    if not self.capture_screenshot(f"capture_{self.capture_count:04d}_VERIFICATION.png"):
                        print("Failed to capture verification screenshot")
                        break
                    
                    print(f"Captured verification screenshot: {verification_image_path}")
                    
                    # Compare the verification image with the previous one
                    if not self.compare_images(current_image_path, verification_image_path):
                        print("✅ Verification confirmed - images are the same, ending control loop")
                        
                        # Save the ending image with special suffix for testing
                        ending_image_path = os.path.join(self.output_directory, f"capture_{self.capture_count:04d}_ENDING.png")
                        try:
                            from PIL import Image
                            img = Image.open(verification_image_path)
                            img.save(ending_image_path)
                            print(f"Saved ending image for testing: {ending_image_path}")
                        except Exception as e:
                            print(f"Could not save ending image: {e}")
                        
                        break
                    else:
                        print("❌ Verification failed - images are different, continuing loop")
                        # Rename the verification image to just the capture count image
                        new_image_path = os.path.join(self.output_directory, f"capture_{self.capture_count:04d}.png")
                        os.rename(verification_image_path, new_image_path)
                        # Set prev_image_path to the new image name
                        prev_image_path = new_image_path
                        continue
            
            # Update previous image path for next iteration
            prev_image_path = current_image_path
        
        # Exit fullscreen
        self.exit_fullscreen()
        print("Control loop completed")
        return True


class WindowControllerGUI:
    """GUI interface for the Window Controller application."""
    
    def __init__(self):
        self.controller = WindowController()
        self.root = tk.Tk()
        self.root.title("Remote Window Controller")
        self.root.geometry("600x500")
        
        self.setup_gui()
        self.refresh_windows()
    
    def setup_gui(self):
        """Set up the GUI components."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Output directory selection
        ttk.Label(main_frame, text="Output Directory:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.output_dir_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.output_dir_var, width=50).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_output_directory).grid(row=0, column=2, padx=5, pady=5)
        
        # Delay configuration
        ttk.Label(main_frame, text="Delay (seconds):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.delay_var = tk.DoubleVar(value=1.0)
        delay_spinbox = ttk.Spinbox(main_frame, from_=0.1, to=10.0, increment=0.1, textvariable=self.delay_var, width=10)
        delay_spinbox.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Window selection
        ttk.Label(main_frame, text="Select Window:").grid(row=2, column=0, sticky=tk.W, pady=5)
        
        # Windows listbox with scrollbar
        listbox_frame = ttk.Frame(main_frame)
        listbox_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        listbox_frame.columnconfigure(0, weight=1)
        listbox_frame.rowconfigure(0, weight=1)
        
        self.windows_listbox = tk.Listbox(listbox_frame, height=15)
        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=self.windows_listbox.yview)
        self.windows_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.windows_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=4, column=0, columnspan=3, pady=10)
        
        ttk.Button(buttons_frame, text="Refresh Windows", command=self.refresh_windows).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Start Control", command=self.start_control).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Exit", command=self.root.quit).pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(main_frame, textvariable=self.status_var).grid(row=5, column=0, columnspan=3, pady=5)
        
        # Configure main frame row weights
        main_frame.rowconfigure(3, weight=1)
    
    def browse_output_directory(self):
        """Open directory browser for output directory selection."""
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)
            self.controller.output_directory = directory
    
    def refresh_windows(self):
        """Refresh the list of available windows."""
        self.status_var.set("Refreshing windows...")
        self.root.update()
        
        self.windows_listbox.delete(0, tk.END)
        windows = self.controller.get_available_windows()
        
        for title, handle in windows:
            self.windows_listbox.insert(tk.END, title)
        
        self.status_var.set(f"Found {len(windows)} windows")
    
    def start_control(self):
        """Start the window control process."""
        # Validate inputs
        if not self.output_dir_var.get():
            messagebox.showerror("Error", "Please select an output directory")
            return
        
        if not self.windows_listbox.curselection():
            messagebox.showerror("Error", "Please select a window")
            return
        
        # Get selected window
        selected_index = self.windows_listbox.curselection()[0]
        selected_title = self.windows_listbox.get(selected_index)
        
        # Set controller parameters
        self.controller.output_directory = self.output_dir_var.get()
        self.controller.delay = self.delay_var.get()
        
        # Create output directory if it doesn't exist
        os.makedirs(self.controller.output_directory, exist_ok=True)
        
        # Start control in a separate thread to avoid blocking GUI
        import threading
        self.status_var.set("Starting control...")
        
        def control_thread():
            try:
                if self.controller.select_window(selected_title):
                    self.root.after(0, lambda: self.status_var.set("Window selected, starting control loop..."))
                    success = self.controller.run_window_control_loop()
                    if success:
                        self.root.after(0, lambda: self.status_var.set("Control completed successfully"))
                        self.root.after(0, lambda: messagebox.showinfo("Success", "Window control completed successfully"))
                    else:
                        self.root.after(0, lambda: self.status_var.set("Control failed"))
                        self.root.after(0, lambda: messagebox.showerror("Error", "Window control failed"))
                else:
                    self.root.after(0, lambda: self.status_var.set("Failed to select window"))
                    self.root.after(0, lambda: messagebox.showerror("Error", "Failed to select the specified window"))
            except Exception as e:
                self.root.after(0, lambda: self.status_var.set(f"Error: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred: {str(e)}"))
        
        threading.Thread(target=control_thread, daemon=True).start()
    
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()


def main():
    """Main function to run the application."""
    print("Starting Remote Window Controller...")
    
    # Check if we're running in GUI mode or command line mode
    try:
        app = WindowControllerGUI()
        app.run()
    except Exception as e:
        print(f"GUI mode failed: {e}")
        print("Falling back to command line mode...")
        run_command_line_mode()


def run_command_line_mode():
    """Run the application in command line mode."""
    controller = WindowController()
    
    print("Available Windows:")
    windows = controller.get_available_windows()
    for i, (title, handle) in enumerate(windows):
        print(f"{i}: {title}")
    
    if not windows:
        print("No windows found!")
        return
    
    # Get user input
    try:
        choice = int(input("Select window number: "))
        if 0 <= choice < len(windows):
            selected_title = windows[choice][0]
        else:
            print("Invalid selection!")
            return
    except ValueError:
        print("Invalid input!")
        return
    
    # Get output directory
    output_dir = input("Enter output directory path: ").strip()
    if not output_dir:
        print("No output directory specified!")
        return
    
    # Get delay
    try:
        delay = float(input("Enter delay in seconds (default 1.0): ") or "1.0")
    except ValueError:
        delay = 1.0
    
    # Set parameters
    controller.output_directory = output_dir
    controller.delay = delay
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Start control
    if controller.select_window(selected_title):
        print(f"Selected window: {selected_title}")
        controller.run_window_control_loop()
    else:
        print("Failed to select window!")


if __name__ == "__main__":
    main()
