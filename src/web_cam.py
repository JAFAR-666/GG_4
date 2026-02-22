from ultralytics import YOLO
import cv2

# Correct model path from inside src folder
model = YOLO("../runs/detect/train2/weights/best.pt")

# Use laptop webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Could not access webcam.")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Failed to read frame from webcam.")
        break

    # YOLO prediction
    results = model(frame)
    annotated = results[0].plot()

    # Show window
    cv2.imshow("GreenGuard - Laptop Camera Detection", annotated)

    # Exit on ESC
    if cv2.waitKey(1) == 27:
        breakQ

cap.release()
cv2.destroyAllWindows()
