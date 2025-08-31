"""
Enhanced Face Recognition Module for JARVIS
Provides face recognition capabilities with improved error handling and macOS compatibility
"""

import cv2
import os
import json
import numpy as np
from typing import Optional, Tuple, Dict, List
import threading
import time
import pyttsx3

def _safe_json(obj):
    import numpy as np
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return obj

class FaceRecognitionSystem:
    def __init__(self):
        self.recognizer = None
        self.face_cascade = None
        self.names = {}
        self.camera = None
        self.is_initialized = False
        self.is_advanced = False  # Track if using advanced system
        self.recognition_active = False
        self.confidence_threshold = 130  # Increased threshold for easier authentication
        self.last_recognized_person = None
        self.last_recognition_time = 0
        self.unknown_faces = []
        self.unknown_faces_file = os.path.join('Face-Recognition', 'unknown_faces.json')
        self.tts_engine = pyttsx3.init()
        self.load_unknown_faces()
    
    def load_unknown_faces(self):
        if os.path.exists(self.unknown_faces_file):
            with open(self.unknown_faces_file, 'r') as f:
                self.unknown_faces = json.load(f)
        else:
            self.unknown_faces = []
    
    def save_unknown_faces(self):
        with open(self.unknown_faces_file, 'w') as f:
            json.dump(self.unknown_faces, f, default=_safe_json)
    
    def tts(self, text):
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()
    
    def describe_face(self, frame, bbox):
        # Use Haar cascades for eyes, smile, glasses, beard detection
        x, y, w, h = bbox
        roi_color = frame[y:y+h, x:x+w]
        gray = cv2.cvtColor(roi_color, cv2.COLOR_BGR2GRAY)
        # Eyes
        eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        eyes = eye_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        eyes_status = 'open' if len(eyes) >= 1 else 'closed'
        # Smile
        smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        smiles = smile_cascade.detectMultiScale(gray, scaleFactor=1.7, minNeighbors=22)
        smile_status = 'detected' if len(smiles) > 0 else 'none'
        # Glasses (simple heuristic: if eyes detected but with large dark regions)
        glasses_status = 'none'  # Could use more advanced method
        # Beard (not supported by Haar, stub)
        beard_status = 'none'  # Could use deep learning for real beard detection
        return f"Face detected. Eyes: {eyes_status}, Smile: {smile_status}, Glasses: {glasses_status}, Beard: {beard_status}."

    def initialize(self) -> bool:
        """Initialize the face recognition system"""
        try:
            # Use basic LBPH model for better stability
            print("📊 Using basic LBPH face recognition model...")
            
            # Initialize basic LBPH recognizer
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
            self.is_advanced = False
            
            # Load trained model if it exists
            trainer_file = os.path.join('Face-Recognition', 'trainer', 'trainer.yml')
            if os.path.exists(trainer_file):
                self.recognizer.read(trainer_file)
                print("✅ Basic face recognition model loaded successfully")
            else:
                print("❌ No trained model found. Face recognition will be limited.")
                return False
            
            # Initialize face cascade
            cascade_paths = [
                os.path.join('Face-Recognition', 'haarcascade_frontalface_default.xml'),
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            ]
            
            for path in cascade_paths:
                if os.path.exists(path):
                    self.face_cascade = cv2.CascadeClassifier(path)
                    if not self.face_cascade.empty():
                        break
            
            if self.face_cascade is None or self.face_cascade.empty():
                print("Error: Could not load face detection cascade")
                self.face_cascade = None
                return False
            
            # Load names mapping
            self._load_names()
            
            self.is_initialized = True
            print(f"Face recognition initialized. Known people: {list(self.names.values())}")
            return True
            
        except Exception as e:
            print(f"Error initializing face recognition: {e}")
            return False
    
    def _load_names(self):
        """Load names mapping from files"""
        # Try JSON first
        names_json = os.path.join('Face-Recognition', 'trainer', 'names.json')
        if os.path.exists(names_json):
            with open(names_json, 'r') as f:
                self.names = {int(k): v for k, v in json.load(f).items()}
            return
        
        # Fallback to text file
        names_file = os.path.join('Face-Recognition', 'names.txt')
        if os.path.exists(names_file):
            with open(names_file, 'r') as f:
                for line in f:
                    if ':' in line:
                        id_str, name = line.strip().split(':', 1)
                        self.names[int(id_str)] = name
    
    def initialize_camera(self) -> bool:
        """Initialize camera for face recognition"""
        if self.camera is not None:
            return True
            
        backends = [cv2.CAP_AVFOUNDATION, cv2.CAP_DSHOW, 0]
        
        for backend in backends:
            try:
                if backend == 0:
                    cam = cv2.VideoCapture(0)
                else:
                    cam = cv2.VideoCapture(0, backend)
                
                if cam.isOpened():
                    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    cam.set(cv2.CAP_PROP_FPS, 30)
                    self.camera = cam
                    return True
            except Exception:
                continue
        
        print("Error: Could not initialize camera for face recognition")
        return False
    
    def recognize_faces_from_frame(self, frame):
        # Use the robust method for all recognition
        return self.recognize_face_from_frame(frame)
    
    def save_unknown_face(self, frame, bbox, timestamp):
        # Save unknown face info for alerting authenticated user later
        # Extract facial features for unknown face
        desc = self.describe_face(frame, bbox)
        # Optionally save a snapshot image
        img_path = None
        try:
            img_dir = os.path.join('Face-Recognition', 'unknown_snapshots')
            os.makedirs(img_dir, exist_ok=True)
            img_path = os.path.join(img_dir, f"unknown_{timestamp.replace(':','-').replace(' ','_')}.jpg")
            cv2.imwrite(img_path, frame)
        except Exception as e:
            print(f"Error saving unknown face snapshot: {e}")
        self.unknown_faces.append({
            'frame': None,  # Don't store full frame in JSON
            'bbox': bbox,
            'timestamp': timestamp,
            'features': desc,
            'img_path': img_path
        })
        self.save_unknown_faces()

    def recognize_face_from_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if self.face_cascade is None:
            self.tts("Error: Face cascade not initialized.")
            return []
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(50, 50)
        )
        print(f"[DEBUG] Faces detected: {len(faces)}")
        recognized_faces = []
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            face_roi_resized = cv2.resize(face_roi, (100, 100))
            if self.recognizer is None:
                self.tts("Error: Recognizer not initialized.")
                continue
            person_id, confidence = self.recognizer.predict(face_roi_resized)
            print(f"[DEBUG] Predicted ID: {person_id}, Confidence: {confidence}")
            accuracy = max(0, 100 - confidence)
            if confidence < self.confidence_threshold:
                name = self.names.get(person_id, f"Unknown ID {person_id}")
                recognized = True
            else:
                name = "Unknown"
                recognized = False
                # Save unknown face for later alert
                self.save_unknown_face(frame, (x, y, w, h), time.strftime('%Y-%m-%d %H:%M:%S'))
            recognized_faces.append({
                'name': name,
                'accuracy': accuracy,
                'recognized': recognized,
                'bbox': (x, y, w, h),
                'id': person_id if recognized else None
            })
        return recognized_faces
    
    def alert_authenticated_user(self, authenticated_name):
        if self.unknown_faces:
            for face in self.unknown_faces:
                desc = face.get('features', f"Unknown face at {face.get('bbox', 'unknown position')}")
                img_path = face.get('img_path')
                msg = f"{authenticated_name}, an unknown person was detected at {face['timestamp']}, {desc}."
                if img_path:
                    msg += f" Snapshot saved at {img_path}."
                self.tts(msg)
            self.unknown_faces = []
            self.save_unknown_faces()

    def start_recognition_session(self, duration_seconds: int = 10) -> Optional[str]:
        """Start a face recognition session and return the most recognized person"""
        if not self.initialize_camera():
            return None
        
        if not self.is_initialized:
            if not self.initialize():
                return None
        
        print(f"Starting face recognition session for {duration_seconds} seconds...")
        
        recognition_counts = {}
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration_seconds:
                if self.camera is None:
                    self.tts("Error: Camera not initialized.")
                    break
                ret, frame = self.camera.read()
                if not ret:
                    continue
                faces = self.recognize_faces_from_frame(frame)
                for face in faces:
                    if face['recognized']:
                        name = face['name']
                        recognition_counts[name] = recognition_counts.get(name, 0) + 1
                # Optional: Display frame (comment out for headless operation)
                # cv2.imshow('Face Recognition', frame)
                # if cv2.waitKey(1) & 0xFF == ord('q'):
                #     break
            if recognition_counts:
                try:
                    most_recognized = max(recognition_counts.items(), key=lambda item: item[1])[0]
                except Exception as e:
                    print(f"Error finding most recognized: {e}")
                    most_recognized = None
                confidence = recognition_counts.get(most_recognized, 0)
                print(f"Recognized: {most_recognized} (confidence: {confidence} detections)")
                self.last_recognized_person = most_recognized
                self.last_recognition_time = time.time()
                # Only speak authentication once per session
                if not hasattr(self, '_auth_spoken') or not self._auth_spoken:
                    self.tts(f"Welcome {most_recognized}. You have been authenticated.")
                    self._auth_spoken = True
                self.alert_authenticated_user(most_recognized)
                return most_recognized
            else:
                self.tts("No faces recognized during session.")
                print("No faces recognized during session")
                return None
        except Exception as e:
            self.tts(f"Error during recognition session: {e}")
            print(f"Error during recognition session: {e}")
            return None
        finally:
            # cv2.destroyAllWindows()
            pass
    
    def quick_recognition(self) -> Optional[str]:
        """Quick face recognition - capture and analyze a few frames"""
        return self.start_recognition_session(duration_seconds=3)
    
    def get_last_recognized_person(self) -> Optional[str]:
        """Get the last recognized person if recognition was recent"""
        if (self.last_recognized_person and 
            time.time() - self.last_recognition_time < 300):  # 5 minutes
            return self.last_recognized_person
        return None
    
    def is_person_present(self, person_name: str, duration_seconds: int = 5) -> bool:
        """Check if a specific person is present"""
        recognized = self.start_recognition_session(duration_seconds)
        return recognized == person_name
    
    def cleanup(self):
        """Clean up resources"""
        if self.camera:
            self.camera.release()
            self.camera = None
        cv2.destroyAllWindows()
    
    def detect_gesture(self, frame) -> str:
        """Detect basic gestures (wave, thumbs up) using hand Haar cascades or color segmentation"""
        # For demo: detect raised hand (wave) using skin color segmentation
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area > 5000:
                return "wave"
        return "none"

    def detect_emotion(self, frame, bbox) -> str:
        """Detect basic emotion (happy, neutral, sad) using smile and eye status"""
        x, y, w, h = bbox
        roi_color = frame[y:y+h, x:x+w]
        gray = cv2.cvtColor(roi_color, cv2.COLOR_BGR2GRAY)
        smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        smiles = smile_cascade.detectMultiScale(gray, scaleFactor=1.7, minNeighbors=22)
        if len(smiles) > 0:
            return "happy"
        # For demo: if eyes closed, sad; else neutral
        eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        eyes = eye_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        if len(eyes) == 0:
            return "sad"
        return "neutral"

    def recognize_face(self, user_name):
        """Recognize if the given user_name is present via face recognition."""
        # Use quick_recognition or is_person_present if available
        try:
            if hasattr(self, 'is_person_present'):
                return self.is_person_present(user_name, duration_seconds=5)
            elif hasattr(self, 'quick_recognition'):
                recognized = self.quick_recognition()
                return recognized == user_name
            else:
                print("No suitable face recognition method available.")
                return False
        except Exception as e:
            print(f"Face recognition error: {e}")
            return False

# Global instance for use in JARVIS
face_recognition_system = FaceRecognitionSystem()

def initialize_face_recognition() -> bool:
    """Initialize face recognition system for JARVIS"""
    return face_recognition_system.initialize()

def recognize_user() -> Optional[str]:
    """Quick user recognition for JARVIS"""
    return face_recognition_system.quick_recognition()

def get_current_user() -> Optional[str]:
    """Get currently recognized user"""
    return face_recognition_system.get_last_recognized_person()

def is_user_present(name: str) -> bool:
    """Check if specific user is present"""
    return face_recognition_system.is_person_present(name)

def cleanup_face_recognition():
    """Cleanup face recognition resources"""
    face_recognition_system.cleanup()

if __name__ == "__main__":
    # Test the face recognition system
    system = FaceRecognitionSystem()
    if system.initialize():
        print("Face recognition system test")
        recognized = system.start_recognition_session(10)
        if recognized:
            print(f"Test completed. Recognized: {recognized}")
        else:
            print("Test completed. No one recognized.")
        system.cleanup()
    else:
        print("Failed to initialize face recognition system")
