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
        os.makedirs(path, exist_ok=True)

        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            print("Error: Cannot access camera")
            return

        print("Camera ready. Press SPACE to capture photos, Q to quit")
        img_counter = 0

        while img_counter < 5:
            ret, frame = cam.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, "Press SPACE", (x, y-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            cv2.imshow("Face Enrollment - Press SPACE to capture, Q to quit", frame)
            key = cv2.waitKey(1)

            if key % 256 == 27:
                break
            elif key % 256 == 32:
                if len(faces) > 0:
                    img_name = f"{path}/image_{img_counter}.jpg"
                    cv2.imwrite(img_name, frame)
                    print(f"Saved: {img_name}")
                    img_counter += 1
                else:
                    print("No face detected!")

        cam.release()
        cv2.destroyAllWindows()
        print(f"Enrollment complete! {img_counter} images saved for {name}")

    def take_attendance(self):
        print("\n" + "="*40)
        print("TAKING ATTENDANCE")
        print("="*40)

        video_capture = cv2.VideoCapture(0)
        if not video_capture.isOpened():
            print("Error: Cannot access camera")
            return

        face_detected = False
        for i in range(50):
            ret, frame = video_capture.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            cv2.imshow("Face Detection - Scanning...", frame)
            cv2.waitKey(100)

            if len(faces) > 0:
                face_detected = True
                break

        video_capture.release()
        cv2.destroyAllWindows()

        if face_detected:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"SUCCESS: Face detected at {timestamp}")
            name = input("Enter your name for attendance: ").strip() or "Student"

            csv_file = "attendance.csv"
            new_data = pd.DataFrame({
                "Name": [name],
                "Time": [timestamp],
                "Date": [datetime.datetime.now().strftime("%Y-%m-%d")]
            })

            if os.path.exists(csv_file):
                new_data.to_csv(csv_file, mode='a', header=False, index=False)
            else:
                new_data.to_csv(csv_file, mode='w', header=True, index=False)
            print(f"Attendance saved for: {name}")
        else:
            print("No face detected during scan.")

    def view_records(self):
        print("\n" + "="*40)
        print("ATTENDANCE RECORDS")
        print("="*40)

        csv_file = "attendance.csv"
        if os.path.exists(csv_file):
            df = pd.read_csv(csv_file)
            if len(df) > 0:
                print(df.to_string(index=False))
            else:
                print("No records found!")
        else:
            print("No attendance records found!")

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
                print("Invalid choice!")

if __name__ == "__main__":
    print("Initializing Face Attendance System...")
    system = FaceAttendanceSystem()
    system.run()