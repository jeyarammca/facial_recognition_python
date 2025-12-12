import cv2
import numpy as np
import os
import glob
import threading
import time

class VideoCamera(object):
    def __init__(self):
        self.video = cv2.VideoCapture(0)
        
        # Load Haar Cascade for face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Initialize LBPH Face Recognizer
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        
        self.names = {} # Map ID (int) -> Name (str)
        self.is_trained = False
        
        self.load_and_train()

    def __del__(self):
        self.video.release()
    
    def release(self):
        if self.video.isOpened():
            self.video.release()

    def load_and_train(self):
        """
        Loads images from 'known_faces', prepares training data, and trains the recognizer.
        Filename format: 'Name.jpg' or 'Name_Timestamp.jpg'. 
        """
        faces = []
        ids = []
        self.names = {}
        
        # Helper to manage name->id mapping
        name_to_id = {}
        current_id = 0
        
        path = "known_faces/*.*"
        files = glob.glob(path)
        
        if not files:
            print("No faces found to train.")
            self.is_trained = False
            return

        print(f"Training on {len(files)} images...")
        
        for file_path in files:
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg')):
                basename = os.path.splitext(os.path.basename(file_path))[0]
                
                # Cleanup name: "John_Doe_123456" -> "John Doe"
                # If there are underscores, it might be Name_Timestamp or just Name
                
                # Heuristic: split by _
                parts = basename.split('_')
                
                # If last part is a long number (timestamp), drop it
                if len(parts) > 1 and parts[-1].isdigit() and len(parts[-1]) > 8:
                    parts.pop()
                    
                name = " ".join(parts).title()
                
                if name not in name_to_id:
                    name_to_id[name] = current_id
                    self.names[current_id] = name
                    current_id += 1
                
                label_id = name_to_id[name]
                
                img = cv2.imread(file_path)
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                
                # Detect faces in the training image to ensure valid data
                faces_rects = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
                
                for (x, y, w, h) in faces_rects:
                    faces.append(gray[y:y+h, x:x+w])
                    ids.append(label_id)
                    # We usually only use the first face found in a training image
                    break 
        
        if faces and ids:
            self.recognizer.train(faces, np.array(ids))
            self.is_trained = True
            print(f"Training complete. Identifiable people: {len(self.names)}")
        else:
            self.is_trained = False

    def get_frame(self):
        success, frame = self.video.read()
        if not success:
            return None

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

        for (x, y, w, h) in faces:
            # Draw premium box
            # Cyan color default
            color = (255, 255, 0) 
            name = "Unknown"
            confidence_text = ""

            if self.is_trained:
                roi_gray = gray[y:y+h, x:x+w]
                id_, confidence = self.recognizer.predict(roi_gray)
                
                # Check confidence (lower is better for LBPH, 0 is perfect match)
                # Heuristic: < 100 is usually a match. < 50 is good match.
                # Tweaked to 100 to allow for less strict matching with single image.
                print(f"Debug: Match ID={id_} Name={self.names.get(id_)} Confidence={confidence}")
                
                if confidence < 100:
                    name = self.names.get(id_, "Unknown")
                    color = (0, 255, 0) 
                    confidence_text = f" ({round(confidence)})"
                else:
                    name = "Unknown"
                    confidence_text = f" ({round(confidence)})"

            # Draw box
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            
            # Label background
            cv2.rectangle(frame, (x, y + h - 35), (x + w, y + h), color, cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            # Show name and raw confidence score for debugging
            cv2.putText(frame, name + confidence_text, (x + 6, y + h - 6), font, 0.6, (0, 0, 0), 1)

        ret, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes()

    def register_face(self, name):
        success, frame = self.video.read()
        if success:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
            
            if len(faces) == 0:
                return False, "No face detected in frame. Please look at the camera."
            
            # If multiple faces, warn (or just take the largest? we'll just allow it but warn)
            if len(faces) > 1:
                return False, "Multiple faces detected. Ensure only one person is in frame."

            safe_name = "".join([c for c in name if c.isalpha() or c.isdigit() or c==' ']).strip().replace(" ", "_")
            if not safe_name:
                return False, "Invalid name"
            
            # Unique filename to allow multiple samples
            timestamp = int(time.time())
            
            # Ensure directory exists
            if not os.path.exists("known_faces"):
                os.makedirs("known_faces")
                
            filename = f"known_faces/{safe_name}_{timestamp}.jpg"
            cv2.imwrite(filename, frame)
            
            # Re-train
            self.load_and_train()
            return True, f"Registered {safe_name}"
        return False, "Could not capture frame"
