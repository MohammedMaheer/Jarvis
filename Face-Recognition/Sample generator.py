import cv2
import os
import sys

def initialize_camera():
    """Initialize camera with fallback options for different platforms"""
    # Try different camera backends
    backends = [cv2.CAP_AVFOUNDATION, cv2.CAP_DSHOW, 0]  # macOS, Windows, default
    
    for backend in backends:
        try:
            if backend == 0:
                cam = cv2.VideoCapture(0)
            else:
                cam = cv2.VideoCapture(0, backend)
            
            if cam.isOpened():
                # Set video properties
                cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cam.set(cv2.CAP_PROP_FPS, 30)
                return cam
        except Exception as e:
            print(f"Failed to initialize camera with backend {backend}: {e}")
            continue
    
    print("Error: Could not initialize camera")
    return None

def initialize_face_detector():
    """Initialize face detector with error handling"""
    try:
        # Try different paths for the cascade file
        cascade_paths = [
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml',
            'haarcascade_frontalface_default.xml',
            os.path.join(os.path.dirname(__file__), 'haarcascade_frontalface_default.xml')
        ]
        
        for path in cascade_paths:
            if os.path.exists(path):
                detector = cv2.CascadeClassifier(path)
                if not detector.empty():
                    return detector
        
        print("Error: Could not load face detection cascade")
        return None
    except Exception as e:
        print(f"Error initializing face detector: {e}")
        return None

# Initialize camera and detector
cam = initialize_camera()
if cam is None:
    sys.exit(1)

detector = initialize_face_detector()
if detector is None:
    cam.release()
    sys.exit(1)

# Create samples directory if it doesn't exist
samples_dir = "samples"
if not os.path.exists(samples_dir):
    os.makedirs(samples_dir)

face_id = input("Enter a Numeric user ID here: ")
name = input("Enter the person's name: ")

#Use integer ID for every new face (0,1,2,3,4,5,6,7,8,9........)

print(f"Taking samples for {name}, look at camera ....... ")
count = 0 # Initializing sampling face count
samples_needed = 30  # Increased for better accuracy

while True:
    ret, img = cam.read() #read the frames using the above created object
    
    if not ret:
        print("Failed to capture image")
        break
        
    converted_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) #The function converts an input image from one color space to another
    
    # Improve detection parameters
    faces = detector.detectMultiScale(
        converted_image, 
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50),
        flags=cv2.CASCADE_SCALE_IMAGE
    )

    for (x,y,w,h) in faces:
        cv2.rectangle(img, (x,y), (x+w,y+h), (255,0,0), 2) #used to draw a rectangle on any image
        count += 1

        # Save the face sample
        face_sample = converted_image[y:y+h,x:x+w]
        cv2.imwrite(f"{samples_dir}/face.{face_id}.{count}.jpg", face_sample)
        # To capture & Save images into the datasets folder

        # Add progress indicator
        cv2.putText(img, f'Sample {count}/{samples_needed}', (x, y-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

    cv2.imshow('Face Sample Collection - Press ESC to exit', img) #Used to display an image in a window

    k = cv2.waitKey(100) & 0xff # Waits for a pressed key
    if k == 27: # Press 'ESC' to stop
        break
    elif count >= samples_needed: # Take more samples for better accuracy
         break

print(f"Collected {count} samples for {name}. Now closing the program....")

# Save name mapping
names_file = "names.txt"
with open(names_file, "a") as f:
    f.write(f"{face_id}:{name}\n")

cam.release()
cv2.destroyAllWindows()
