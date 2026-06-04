import cv2
import os
import datetime
import pandas as pd
import time

class SimpleFaceAttendance:
    def __init__(self):
        self.face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.attendance_file = "attendance.csv"
        
    def force_close_camera(self):
        """Force close any camera that might be stuck"""
        try:
            # Try to release any open camera
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                cap.release()
            cv2.destroyAllWindows()
            time.sleep(1)  # Wait for cleanup
        except:
            pass
    
    def enroll_face(self):
        print("\n" + "="*50)
        print("ENROLL FACE")
        print("="*50)
        
        name = input("Enter your name: ").strip()
        if not name:
            print("Name cannot be empty!")
            return
            
        if not os.path.exists("dataset"):
            os.makedirs("dataset")
            
        path = f"dataset/{name}"
        if not os.path.exists(path):
            os.makedirs(path)
            
        # Force close any previous camera
        self.force_close_camera()
        time.sleep(1)
            
        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            print(" Error: Cannot access camera")
            return
            
        print(" Camera started - Press SPACE to capture, Q to quit")
        
        img_counter = 0
        
        while img_counter < 5:
            ret, frame = cam.read()
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_detector.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Face: {img_counter}/5", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
            cv2.imshow("Press SPACE to capture, Q to quit", frame)
            
            key = cv2.waitKey(1)
            if key % 256 == 27 or key % 256 == ord('q'):
                break
            elif key % 256 == 32:
                if len(faces) > 0:
                    img_name = f"{path}/face_{img_counter}.jpg"
                    cv2.imwrite(img_name, frame)
                    img_counter += 1
                    print(f"Saved: {img_counter}/5")
                else:
                    print(" No face detected!")
                    
        cam.release()
        cv2.destroyAllWindows()
        print(f"✅ Enrollment completed for {name}!")
    
    def test_camera_with_retry(self, retries=3):
        """Test camera with multiple retries"""
        for attempt in range(retries):
            print(f"🔍 Camera test attempt {attempt + 1}/{retries}...")
            
            # Force close any previous camera
            self.force_close_camera()
            time.sleep(2)  # Longer wait between attempts
            
            cap = cv2.VideoCapture(0)
            time.sleep(1)  # Wait for camera to initialize
            
            if not cap.isOpened():
                print(f" Attempt {attempt + 1}: Camera failed to open")
                cap.release()
                continue
            
            # Try to read a frame
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                print(" Camera test SUCCESS: Camera is working!")
                return True
            else:
                print(f"Attempt {attempt + 1}: Can open camera but cannot read frames")
        
        print(" All camera test attempts failed!")
        return False
    
    def take_attendance_with_camera(self):
        """OPTION 2 - IMPROVED CAMERA ATTENDANCE WITH RETRIES"""
        print("\n" + "="*50)
        print(" CAMERA ATTENDANCE SYSTEM")
        print("="*50)
        
        # Get enrolled people
        enrolled_people = []
        if os.path.exists("dataset"):
            enrolled_people = [name for name in os.listdir("dataset") if os.path.isdir(os.path.join("dataset", name))]
        
        if not enrolled_people:
            print("No people enrolled! Please enroll first.")
            return
            
        print(f" Enrolled people: {', '.join(enrolled_people)}")
        
        # TEST CAMERA WITH RETRIES
        print("\n🔍 Testing camera access (with retries)...")
        if not self.test_camera_with_retry():
            print("\nCANNOT PROCEED: Camera failed all tests")
            print("💡 Camera works in enrollment but not attendance")
            print("💡 This is a camera resource conflict")
            print("💡 Please use Option 4 (Shortcut) for now")
            return
        
        print("\n Starting camera attendance...")
        print(" Please wait for camera to initialize...")
        
        # Force close any previous camera and wait
        self.force_close_camera()
        time.sleep(3)  # Longer wait before opening camera
        
        # Open camera for actual attendance
        video_capture = cv2.VideoCapture(0)
        time.sleep(2)  # Wait for camera to fully initialize
        
        if not video_capture.isOpened():
            print(" ERROR: Camera failed to open during attendance!")
            print("Camera resource is busy or locked")
            return
        
        print(" Camera opened successfully!")
        print(" Look at the camera for 3 seconds")
        print(" Attendance will be marked after face detection")
        print(" Press Q to quit camera")
        
        face_detected = False
        detection_start_time = None
        camera_working = True
        frames_processed = 0
        
        print(" Camera window should appear now...")
        
        while camera_working:
            ret, frame = video_capture.read()
            frames_processed += 1
            
            if not ret:
                print(" Error: Cannot read from camera!")
                camera_working = False
                break
                
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_detector.detectMultiScale(gray, 1.3, 5)
            
            current_time = time.time()
            
            # Process detected faces
            for (x, y, w, h) in faces:
                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                if not face_detected:
                    face_detected = True
                    detection_start_time = current_time
                    print(" Face detected! Starting 3-second countdown...")
                
                # Show countdown
                if face_detected:
                    elapsed_time = current_time - detection_start_time
                    countdown = max(0, 3 - int(elapsed_time))
                    status_text = f"Countdown: {countdown}s"
                    cv2.putText(frame, status_text, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Mark attendance after 3 seconds
                if face_detected and (current_time - detection_start_time) >= 3:
                    print(" 3 seconds completed! Marking attendance...")
                    
                    # MARK ATTENDANCE HERE
                    self.mark_attendance_from_camera(enrolled_people)
                    
                    # Show confirmation on camera
                    cv2.putText(frame, "ATTENDANCE MARKED!", (x, y-40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                    
                    # Wait a moment to show the message
                    cv2.imshow("Camera Attendance", frame)
                    cv2.waitKey(2000)  # Show for 2 seconds
                    
                    camera_working = False  # Exit after marking attendance
                    break
                    
            else:
                # No faces detected - reset
                if face_detected:
                    face_detected = False
                    detection_start_time = None
                    print(" Face lost - resetting countdown")
            
            # Display instructions on camera
            cv2.putText(frame, "Look at camera for 3 seconds - Press Q to quit", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Show the camera feed
            cv2.imshow("Camera Attendance - Face Detection", frame)
            
            # Press Q to quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("  Manual quit requested")
                break
                
            # Safety: Break if too many frames processed without camera window
            if frames_processed > 100 and not face_detected:
                print("  Camera might not be displaying properly")
                break
                
        # Cleanup
        video_capture.release()
        cv2.destroyAllWindows()
        print(f" Camera attendance session ended. Frames processed: {frames_processed}")
    
    def mark_attendance_from_camera(self, enrolled_people):
        """Mark attendance ONLY when camera actually detected face"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        print(f"\n MARKING ATTENDANCE FROM CAMERA DETECTION")
        print(" Time:", timestamp)
        
        # Select name
        if len(enrolled_people) == 1:
            name = enrolled_people[0]
            print(f" Using your enrolled name: {name}")
        else:
            print("\n👥 Multiple people enrolled. Select your name:")
            for i, person in enumerate(enrolled_people, 1):
                print(f"{i}. {person}")
            
            try:
                choice = int(input("Enter choice number: "))
                if 1 <= choice <= len(enrolled_people):
                    name = enrolled_people[choice - 1]
                else:
                    name = input("Enter your name: ").strip() or "Unknown"
            except:
                name = input("Enter your name: ").strip() or "Unknown"
        
        # Save to CSV
        try:
            data_line = f"{name},{timestamp},{today}\n"
            
            if not os.path.exists(self.attendance_file):
                with open(self.attendance_file, 'w') as f:
                    f.write("Name,Time,Date\n")
                    f.write(data_line)
                print(" Created new attendance file!")
            else:
                with open(self.attendance_file, 'a') as f:
                    f.write(data_line)
                print(" Appended to existing attendance file!")
            
            print(f" CAMERA ATTENDANCE SUCCESS: {name} at {timestamp}")
            
            # Verify
            self.verify_attendance_file()
            
        except Exception as e:
            print(f" Error saving attendance: {e}")
    
    def shortcut_mark_attendance(self):
        """OPTION 4 - SHORTCUT WITHOUT CAMERA"""
        print("\n" + "="*50)
        print(" SHORTCUT ATTENDANCE MARKING")
        print("="*50)
        print(" This will mark attendance without camera")
        print(" Use this if camera is not working")
        
        # Get enrolled people
        enrolled_people = []
        if os.path.exists("dataset"):
            enrolled_people = [name for name in os.listdir("dataset") if os.path.isdir(os.path.join("dataset", name))]
        
        if not enrolled_people:
            print("❌ No people enrolled! Please enroll first.")
            return
        
        # Select name
        if len(enrolled_people) == 1:
            name = enrolled_people[0]
            print(f" Using your enrolled name: {name}")
        else:
            print("\n👥 Select your name:")
            for i, person in enumerate(enrolled_people, 1):
                print(f"{i}. {person}")
            
            try:
                choice = int(input("Enter number: "))
                name = enrolled_people[choice - 1] if 1 <= choice <= len(enrolled_people) else enrolled_people[0]
            except:
                name = enrolled_people[0]
        
        # MARK ATTENDANCE IMMEDIATELY
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        print(f"\n MARKING ATTENDANCE FOR: {name}")
        print(f" Time: {timestamp}")
        
        try:
            data_line = f"{name},{timestamp},{today}\n"
            
            if not os.path.exists(self.attendance_file):
                with open(self.attendance_file, 'w') as f:
                    f.write("Name,Time,Date\n")
                    f.write(data_line)
                print("✅ Created new attendance file!")
            else:
                with open(self.attendance_file, 'a') as f:
                    f.write(data_line)
                print("✅ Appended to existing attendance file!")
            
            print(f" SUCCESS: {name}'s attendance marked!")
            
            # Verify
            self.verify_attendance_file()
            
        except Exception as e:
            print(f" Error: {e}")
    
    def verify_attendance_file(self):
        """Verify attendance file"""
        if os.path.exists(self.attendance_file):
            try:
                with open(self.attendance_file, 'r') as f:
                    content = f.read()
                print(" Current attendance file:")
                print("=" * 40)
                print(content)
                print("=" * 40)
            except:
                print("⚠️  Could not read attendance file")
    
    def view_attendance(self):
        print("\n" + "="*50)
        print("ATTENDANCE RECORDS")
        print("="*50)
        
        if not os.path.exists(self.attendance_file):
            print("❌ No attendance file found!")
            print("💡 Please use Option 2 or 4 to mark attendance first")
            return
            
        try:
            with open(self.attendance_file, 'r') as f:
                lines = f.readlines()
            
            if len(lines) <= 1:
                print("❌ No attendance records found!")
                return
                
            print(f" Total Records: {len(lines) - 1}")
            print("\n" + "="*60)
            print("ATTENDANCE RECORDS:")
            print("="*60)
            
            # Show header
            header = lines[0].strip().split(',')
            print(f"👤 {header[0]:12} | ⏰ {header[1]:19} | 📅 {header[2]}")
            print("-" * 60)
            
            # Show records
            for line in lines[1:]:
                if line.strip():
                    parts = line.strip().split(',')
                    if len(parts) >= 3:
                        name, time_val, date_val = parts[0], parts[1], parts[2]
                        print(f"👤 {name:12} | ⏰ {time_val:19} | 📅 {date_val}")
            
            print("=" * 60)
            
        except Exception as e:
            print(f" Error: {e}")
    
    def run(self):
        while True:
            print("\n" + "="*50)
            print(" FACE ATTENDANCE SYSTEM")
            print("="*50)
            print("1.  Enroll Face")
            print("2.  Take Attendance (Camera - IMPROVED)")
            print("3.  View Records") 
            print("4.  SHORTCUT - Mark Attendance (No Camera)")
            print("5.  Exit")
            print("="*50)
            
            choice = input("Choose option (1-5): ").strip()
            
            if choice == '1':
                self.enroll_face()
            elif choice == '2':
                self.take_attendance_with_camera()
            elif choice == '3':
                self.view_attendance()
            elif choice == '4':
                self.shortcut_mark_attendance()
            elif choice == '5':
                print(" Thank you!")
                break
            else:
                print(" Invalid choice!")

# Run the system
if __name__ == "__main__":
    print(" Starting Improved Face Attendance System...")
    system = SimpleFaceAttendance()
    system.run()