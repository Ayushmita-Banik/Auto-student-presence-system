import cv2
import os
import datetime
import pandas as pd

class FaceAttendanceSystem:
    def __init__(self):
        self.face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
    def enroll_face(self):
        print("\n" + "="*40)
        print("FACE ENROLLMENT")
        print("="*40)
        
        name = input("Enter the person's name: ").strip()
        if not name:
            print("Name cannot be empty!")
            return
            
        path = f"dataset/{name}"
        
        # Create folders if they don't exist
        if not os.path.exists("dataset"):
            os.makedirs("dataset")
        if not os.path.exists(path):
            os.makedirs(path)
            
        # Open camera
        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            print("Error: Cannot access camera")
            return
            
        print("Camera ready. Press SPACE to capture photos, Q to quit")
        print("Make sure your face is clearly visible")
        img_counter = 0
        
        while img_counter < 5:  # Capture 5 images
            ret, frame = cam.read()
            if not ret:
                print("Failed to grab frame")
                break
                
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
            
            # Draw rectangles around detected faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, "Face Detected - Press SPACE", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
            # Show the video feed
            cv2.imshow("Face Enrollment - Press SPACE to capture, Q to quit", frame)
            
            # Check for key presses
            key = cv2.waitKey(1)
            if key % 256 == 27:  # ESC key
                print("Quitting enrollment...")
                break
            elif key % 256 == 32:  # SPACE key
                if len(faces) > 0:
                    # Save the image
                    img_name = f"{path}/image_{img_counter}.jpg"
                    success = cv2.imwrite(img_name, frame)
                    
                    if success:
                        print(f"Saved: {img_name}")
                        img_counter += 1
                    else:
                        print(f"Error: Failed to save {img_name}")
                else:
                    print("No face detected! Please position yourself in frame and try again.")
                    
        # Cleanup
        cam.release()
        cv2.destroyAllWindows()
        print(f"Enrollment complete! {img_counter} images saved for {name}")
        
    def take_attendance(self):
        print("\n" + "="*40)
        print("TAKING ATTENDANCE") 
        print("="*40)
        print("Scanning for face... (5 seconds)")
        
        # Open camera
        video_capture = cv2.VideoCapture(0)
        if not video_capture.isOpened():
            print("Error: Cannot access camera")
            return
            
        face_detected = False
        # Quick scan for 5 seconds
        for i in range(50):
            ret, frame = video_capture.read()
            if not ret:
                break
                
            # Convert to grayscale and detect faces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
            
            # Show detection in real-time
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, "Scanning...", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            cv2.imshow("Face Detection - Scanning...", frame)
            cv2.waitKey(100)  # Wait 100ms between frames
            
            if len(faces) > 0:
                face_detected = True
                break
                
        # Cleanup camera
        video_capture.release()
        cv2.destroyAllWindows()
        
        if face_detected:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"SUCCESS: Face detected at {timestamp}")
            
            name = input("Enter your name for attendance: ").strip()
            if not name:
                name = "Student"
                
            # Save to CSV file
            csv_file = "attendance.csv"
            new_data = pd.DataFrame({
                "Name": [name],
                "Time": [timestamp],
                "Date": [datetime.datetime.now().strftime("%Y-%m-%d")]
            })
            
            try:
                if os.path.exists(csv_file):
                    new_data.to_csv(csv_file, mode='a', header=False, index=False)
                else:
                    new_data.to_csv(csv_file, mode='w', header=True, index=False)
                print(f"Attendance saved for: {name}")
                print(f"Record saved to: {csv_file}")
            except Exception as e:
                print(f"Error saving attendance: {e}")
        else:
            print("No face detected during scan.")
            print("Please ensure:")
            print("- Good lighting")
            print("- Face the camera directly")
            print("- No obstructions")
            
    def view_records(self):
        print("\n" + "="*40)
        print("ATTENDANCE RECORDS")
        print("="*40)
        
        csv_file = "attendance.csv"
        if os.path.exists(csv_file):
            try:
                df = pd.read_csv(csv_file)
                if len(df) > 0:
                    print(f"Total attendance records: {len(df)}")
                    print(f"Unique people: {df['Name'].nunique()}")
                    print("\nAll Records:")
                    print("-" * 50)
                    print(df.to_string(index=False))
                    print("-" * 50)
                else:
                    print("No records found in file!")
            except Exception as e:
                print(f"Error reading file: {e}")
        else:
            print("No attendance records found!")
            print("Take attendance first to create records.")
            
    def run(self):
        while True:
            print("\n" + "="*50)
            print("FACE RECOGNITION ATTENDANCE SYSTEM")
            print("="*50)
            print("1. Enroll New Person")
            print("2. Take Attendance")
            print("3. View Records") 
            print("4. Exit System")
            print("="*50)
            
            choice = input("\nChoose option (1-4): ").strip()
            
            if choice == '1':
                self.enroll_face()
            elif choice == '2':
                self.take_attendance()
            elif choice == '3':
                self.view_records()
            elif choice == '4':
                print("Thank you for using the Face Attendance System!")
                break
            else:
                print("Invalid choice! Please enter 1, 2, 3, or 4.")

# Run the system
if __name__ == "__main__":
    print("Initializing Face Attendance System...")
    system = FaceAttendanceSystem()
    system.run()