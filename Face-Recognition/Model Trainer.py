import cv2
import numpy as np
from PIL import Image #pillow package
import os

# Paths
path = 'samples' # Path for samples already taken
trainer_dir = 'trainer'

# Create trainer directory if it doesn't exist
if not os.path.exists(trainer_dir):
    os.makedirs(trainer_dir)

def initialize_recognizer_and_detector():
    """Initialize face recognizer and detector with error handling"""
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
    except AttributeError:
        print("Error: OpenCV face recognition module not available")
        print("Install opencv-contrib-python: pip install opencv-contrib-python")
        return None, None
    
    # Try different paths for the cascade file
    cascade_paths = [
        "haarcascade_frontalface_default.xml",
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml",
        os.path.join(os.path.dirname(__file__), "haarcascade_frontalface_default.xml")
    ]
    
    detector = None
    for cascade_path in cascade_paths:
        if os.path.exists(cascade_path):
            detector = cv2.CascadeClassifier(cascade_path)
            if not detector.empty():
                break
    
    if detector is None or detector.empty():
        print("Error: Could not load face detection cascade")
        return None, None
    
    return recognizer, detector

recognizer, detector = initialize_recognizer_and_detector()
if recognizer is None or detector is None:
    exit(1)


def Images_And_Labels(path): # function to fetch the images and labels
    if not os.path.exists(path):
        print(f"Error: Sample directory '{path}' does not exist")
        return [], []
    
    imagePaths = [os.path.join(path,f) for f in os.listdir(path) if f.endswith('.jpg')]
    
    if not imagePaths:
        print(f"Error: No image samples found in '{path}'")
        return [], []
    
    faceSamples=[]
    ids = []

    for imagePath in imagePaths: # to iterate particular image path
        try:
            gray_img = Image.open(imagePath).convert('L') # convert it to grayscale
            img_arr = np.array(gray_img,'uint8') #creating an array

            # Extract ID from filename (face.ID.count.jpg)
            filename = os.path.split(imagePath)[-1]
            id = int(filename.split(".")[1])
            
            # Try face detection first
            faces = detector.detectMultiScale(img_arr, scaleFactor=1.1, minNeighbors=3, minSize=(30, 30))

            if len(faces) > 0:
                # Use detected face regions
                for (x,y,w,h) in faces:
                    face_roi = img_arr[y:y+h,x:x+w]
                    # Resize to standard size
                    face_resized = cv2.resize(face_roi, (100, 100))
                    faceSamples.append(face_resized)
                    ids.append(id)
            else:
                # If no face detected, assume the whole image is a face (pre-cropped)
                print(f"No face detected in {filename}, using whole image as face")
                face_resized = cv2.resize(img_arr, (100, 100))
                faceSamples.append(face_resized)
                ids.append(id)
                
        except Exception as e:
            print(f"Error processing {imagePath}: {e}")
            continue

    return faceSamples,ids

def load_names():
    """Load names mapping from file"""
    names = {}
    names_file = "names.txt"
    if os.path.exists(names_file):
        with open(names_file, 'r') as f:
            for line in f:
                if ':' in line:
                    id_str, name = line.strip().split(':', 1)
                    names[int(id_str)] = name
    return names

print ("Training faces. It will take a few seconds. Wait ...")

faces,ids = Images_And_Labels(path)

if not faces:
    print("No face samples found. Please run the sample generator first.")
    exit(1)

print(f"Found {len(faces)} face samples for {len(set(ids))} different people")

recognizer.train(faces, np.array(ids))
recognizer.write(os.path.join(trainer_dir, 'trainer.yml'))  # Save the trained model

# Save names mapping for recognition
names = load_names()
names_json = os.path.join(trainer_dir, 'names.json')
import json
with open(names_json, 'w') as f:
    json.dump(names, f, indent=2)

print("Model trained successfully!")
print(f"Trained model saved to {trainer_dir}/trainer.yml")
print(f"Names mapping saved to {trainer_dir}/names.json")
