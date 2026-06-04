import cv2
import os
import datetime
import pandas as np

print("=== SIMPLE FACE ATTENDANCE SYSTEM ===")
print("This system detects faces and logs attendance based on detection")
print("Press 'Q' to quit")

# Initialize face detector
face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Initialize attendance CSV file
csv_file = "attendance.csv"
attendance_marked = False

# Initialize webcam
video_capture = cv2.VideoCapture(0)
if not video_capture.isOpened():
    print("Error: Cannot access camera")
    exit()

video_capture.set(3, 640)  # width
video_capture.set(4, 480)  # height

print("Camera started. Looking for faces...")

while True:
    ret, frame = video_capture.read()
    if not ret:
        print("Failed to grab frame")
        break

    # Convert to grayscale for face detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Detect faces
    faces = face_detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    # Draw rectangles around faces and mark attendance
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(frame, "Face Detected", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Mark attendance for the first face detected
        if not attendance_marked:
            attendance_marked = True
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"ATTENDANCE MARKED at {timestamp}")
            
            # Save to CSV (you can customize the name later)
            import pandas as pd
            new_data = pd.DataFrame({
                "Name": ["Detected Person"],
                "Time": [timestamp],
                "Date": [datetime.datetime.now().strftime("%Y-%m-%d")]
            })
            
            try:
                if os.path.exists(csv_file):
                    new_data.to_csv(csv_file, mode='a', header=False, index=False)
                else:
                    new_data.to_csv(csv_file, mode='w', header=True, index=False)
                print(f"Saved to: {csv_file}")
            except Exception as e:
                print(f"Error saving to CSV: {e}")

    # Display the frame
    cv2.imshow('Face Detection Attendance - Press Q to quit', frame)

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
video_capture.release()
cv2.destroyAllWindows()
print("Session ended.")