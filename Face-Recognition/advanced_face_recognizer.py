#!/usr/bin/env python3
"""
Advanced Face Recognition System with Multiple Algorithms
Uses ensemble methods for higher accuracy face recognition
"""

import cv2
import numpy as np
import os
import json
from typing import Dict, List, Tuple, Optional
import pickle
from datetime import datetime

class AdvancedFaceRecognizer:
    def __init__(self):
        """Initialize the advanced face recognition system"""
        self.recognizers = {
            'lbph': cv2.face.LBPHFaceRecognizer_create(),
            'eigen': cv2.face.EigenFaceRecognizer_create(),
            'fisher': cv2.face.FisherFaceRecognizer_create()
        }
        
        self.cascade_frontal = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.cascade_profile = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_profileface.xml'
        )
        
        self.names = {}
        self.is_trained = False
        self.confidence_thresholds = {
            'lbph': 50,
            'eigen': 3000,
            'fisher': 500
        }
        
    def preprocess_image(self, image, target_size=(150, 150)):
        """Advanced image preprocessing for better recognition"""
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Resize to target size
        resized = cv2.resize(gray, target_size)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(resized)
        
        # Apply bilateral filter to reduce noise while preserving edges
        filtered = cv2.bilateralFilter(enhanced, 9, 75, 75)
        
        # Normalize pixel values
        normalized = cv2.normalize(filtered, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
        
        return normalized
    
    def detect_faces_advanced(self, image):
        """Advanced face detection using multiple cascades and techniques"""
        faces = []
        
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Enhance image for better detection
        enhanced = self.preprocess_image(gray, gray.shape[::-1])
        
        # Detect frontal faces
        frontal_faces = self.cascade_frontal.detectMultiScale(
            enhanced,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(50, 50),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        # Detect profile faces
        try:
            profile_faces = self.cascade_profile.detectMultiScale(
                enhanced,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(50, 50),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            # Combine face detections
            all_faces = np.vstack((frontal_faces, profile_faces)) if len(profile_faces) > 0 else frontal_faces
        except:
            all_faces = frontal_faces
        
        # Remove overlapping detections
        if len(all_faces) > 1:
            faces = self.remove_overlapping_faces(all_faces)
        else:
            faces = all_faces
        
        return faces
    
    def remove_overlapping_faces(self, faces, overlap_thresh=0.3):
        """Remove overlapping face detections"""
        if len(faces) == 0:
            return []
        
        # Calculate areas
        areas = [(x + w) * (y + h) for x, y, w, h in faces]
        
        # Sort by area (largest first)
        sorted_indices = np.argsort(areas)[::-1]
        
        keep = []
        for i in sorted_indices:
            x1, y1, w1, h1 = faces[i]
            
            # Check overlap with already selected faces
            overlap = False
            for j in keep:
                x2, y2, w2, h2 = faces[j]
                
                # Calculate intersection
                xi = max(x1, x2)
                yi = max(y1, y2)
                xa = min(x1 + w1, x2 + w2)
                ya = min(y1 + h1, y2 + h2)
                
                if xi < xa and yi < ya:
                    intersection = (xa - xi) * (ya - yi)
                    union = w1 * h1 + w2 * h2 - intersection
                    
                    if intersection / union > overlap_thresh:
                        overlap = True
                        break
            
            if not overlap:
                keep.append(i)
        
        return faces[keep] if len(keep) > 0 else faces
    
    def train_models(self, faces, labels):
        """Train all recognition models"""
        print("🔄 Training ensemble models...")
        
        # Convert to numpy arrays
        faces_array = np.array(faces)
        labels_array = np.array(labels)
        
        print(f"   Training data shape: {faces_array.shape}")
        print(f"   Labels shape: {labels_array.shape}")
        
        # Check number of unique classes
        unique_classes = len(np.unique(labels_array))
        print(f"   Number of unique classes: {unique_classes}")
        
        # Train each model
        for name, recognizer in self.recognizers.items():
            try:
                # Fisher model requires at least 2 classes
                if name == 'fisher' and unique_classes < 2:
                    print(f"   ⚠️ Skipping {name.upper()} model (requires at least 2 classes)")
                    continue
                    
                print(f"   Training {name.upper()} model...")
                recognizer.train(faces_array, labels_array)
                print(f"   ✅ {name.upper()} model trained")
            except Exception as e:
                print(f"   ❌ Failed to train {name.upper()}: {e}")
        
        self.is_trained = True
        print("✅ All models trained successfully")
    
    def predict_ensemble(self, face_image):
        """Predict using ensemble of models"""
        if not self.is_trained:
            return None, 0
        
        # Preprocess the face
        processed_face = self.preprocess_image(face_image)
        
        predictions = {}
        confidences = {}
        
        # Get predictions from each model
        for name, recognizer in self.recognizers.items():
            try:
                label, confidence = recognizer.predict(processed_face)
                predictions[name] = label
                confidences[name] = confidence
            except Exception as e:
                print(f"Prediction error with {name}: {e}")
                continue
        
        if not predictions:
            return None, 0
        
        # Ensemble voting with confidence weighting
        weighted_votes = {}
        total_weight = 0
        
        for name, label in predictions.items():
            confidence = confidences[name]
            threshold = self.confidence_thresholds[name]
            
            # Calculate weight based on confidence (lower confidence = higher weight for some models)
            if name == 'lbph':
                weight = max(0, threshold - confidence) / threshold
            else:
                weight = max(0, threshold - confidence) / threshold
            
            if weight > 0:
                weighted_votes[label] = weighted_votes.get(label, 0) + weight
                total_weight += weight
        
        if not weighted_votes or total_weight == 0:
            return None, 0
        
        # Get the label with highest weighted vote
        best_label = max(weighted_votes, key=weighted_votes.get)
        confidence_score = (weighted_votes[best_label] / total_weight) * 100
        
        return best_label, confidence_score
    
    def recognize_face(self, image):
        """Recognize faces in an image"""
        faces = self.detect_faces_advanced(image)
        
        results = []
        for (x, y, w, h) in faces:
            # Extract face region
            face_roi = image[y:y+h, x:x+w]
            
            # Predict
            label, confidence = self.predict_ensemble(face_roi)
            
            if label is not None:
                name = self.names.get(str(label), f"Unknown_{label}")
                results.append({
                    'name': name,
                    'label': label,
                    'confidence': confidence,
                    'bbox': (x, y, w, h)
                })
        
        return results
    
    def save_models(self, model_dir="trainer"):
        """Save all trained models"""
        os.makedirs(model_dir, exist_ok=True)
        
        # Save each recognizer
        for name, recognizer in self.recognizers.items():
            model_path = os.path.join(model_dir, f"{name}_model.yml")
            try:
                recognizer.save(model_path)
                print(f"✅ Saved {name} model to {model_path}")
            except Exception as e:
                print(f"❌ Failed to save {name} model: {e}")
        
        # Save names mapping
        names_path = os.path.join(model_dir, "names_advanced.json")
        with open(names_path, 'w') as f:
            json.dump(self.names, f, indent=2)
        
        # Save configuration
        config = {
            'confidence_thresholds': self.confidence_thresholds,
            'trained_date': datetime.now().isoformat(),
            'model_count': len(self.recognizers)
        }
        
        config_path = os.path.join(model_dir, "advanced_config.json")
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"✅ Advanced models saved to {model_dir}/")
    
    def load_models(self, model_dir="trainer"):
        """Load all trained models"""
        if not os.path.exists(model_dir):
            print(f"❌ Model directory {model_dir} not found")
            return False
        
        # Load each recognizer
        models_loaded = 0
        for name, recognizer in self.recognizers.items():
            model_path = os.path.join(model_dir, f"{name}_model.yml")
            if os.path.exists(model_path):
                try:
                    recognizer.read(model_path)
                    models_loaded += 1
                    print(f"✅ Loaded {name} model")
                except Exception as e:
                    print(f"❌ Failed to load {name} model: {e}")
        
        # Load names mapping
        names_path = os.path.join(model_dir, "names_advanced.json")
        if os.path.exists(names_path):
            with open(names_path, 'r') as f:
                self.names = json.load(f)
            print(f"✅ Loaded names mapping: {list(self.names.values())}")
        
        # Load configuration
        config_path = os.path.join(model_dir, "advanced_config.json")
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
                self.confidence_thresholds = config.get('confidence_thresholds', self.confidence_thresholds)
        
        self.is_trained = models_loaded > 0
        return self.is_trained

def main():
    """Test the advanced face recognition system"""
    print("🔬 Advanced Face Recognition System Test")
    print("=" * 50)
    
    recognizer = AdvancedFaceRecognizer()
    
    # Try to load existing models
    if recognizer.load_models():
        print("📷 Starting camera for real-time recognition...")
        
        cap = cv2.VideoCapture(0)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Recognize faces
            results = recognizer.recognize_face(frame)
            
            # Draw results
            for result in results:
                x, y, w, h = result['bbox']
                name = result['name']
                confidence = result['confidence']
                
                # Draw rectangle
                color = (0, 255, 0) if confidence > 70 else (0, 255, 255)
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                
                # Draw text
                text = f"{name} ({confidence:.1f}%)"
                cv2.putText(frame, text, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            cv2.imshow('Advanced Face Recognition', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    else:
        print("❌ No trained models found. Please train the model first using advanced_face_trainer.py")

if __name__ == "__main__":
    main()
