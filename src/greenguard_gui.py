import cv2
from ultralytics import YOLO
import tkinter as tk
from tkinter import Label, Button
from PIL import Image, ImageTk
import threading
import time
from playsound import playsound
import os

# Load your trained YOLO model
model = YOLO("../runs/detect/train2/weights/best.pt")

# Audio file for alert (place this file in the same folder)
SOUND_FILE = "alert.wav"

# GUI Window
window = tk.Tk()
window.title("GreenGuard - Weed Detection System")
window.geometry("900x700")
window.configure(bg="#1e1e1e")

# Global variables
running = False
cap = None
last_weed_count = 0
last_alert_time = 0.0
ALERT_COOLDOWN = 1.0  # seconds between sound alerts

# Display area
video_label = Label(window, bg="#1e1e1e")
video_label.pack(pady=20)

count_label = Label(window, text="Weed Count: 0", fg="white", bg="#1e1e1e", font=("Arial", 18))
count_label.pack()

status_label = Label(window, text="Status: Stopped", fg="red", bg="#1e1e1e", font=("Arial", 16))
status_label.pack(pady=5)


def play_sound(sound_path):
    """Play alert sound in background."""
    if os.path.exists(sound_path):
        threading.Thread(target=playsound, args=(sound_path,), daemon=True).start()


def start_detection():
    global running, cap
    if not running:
        running = True
        status_label.config(text="Status: Running", fg="green")
        cap = cv2.VideoCapture(0)
        threading.Thread(target=update_frame, daemon=True).start()


def stop_detection():
    global running, cap
    running = False
    status_label.config(text="Status: Stopped", fg="red")
    if cap:
        cap.release()


def update_frame():
    global running, cap, last_weed_count, last_alert_time

    while running:
        ret, frame = cap.read()
        if not ret:
            continue

        # YOLO prediction
        results = model(frame)
        annotated = results[0].plot()

        # -------------------------------
        # ✅ Correct Weed Count Detection
        # -------------------------------
        weed_count = 0
        boxes = results[0].boxes

        if boxes is not None:
            for box in boxes:
                cls_id = int(box.cls.item())  # extract class ID

                if cls_id == 1:  # weed = class 1
                    weed_count += 1

        # update label
        count_label.config(text=f"Weed Count: {weed_count}")

        # -------------------------------
        # 🔔 Play alert sound when new weed appears
        # -------------------------------
        now = time.time()
        if weed_count > last_weed_count and (now - last_alert_time) >= ALERT_COOLDOWN:
            last_alert_time = now
            play_sound(SOUND_FILE)

        last_weed_count = weed_count

        # Convert to Tkinter image
        img = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(img)
        img = img.resize((800, 500))
        imgtk = ImageTk.PhotoImage(image=img)

        video_label_
