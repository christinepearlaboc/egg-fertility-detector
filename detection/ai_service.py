import os
from ultralytics import YOLO

# 1. Define the full path to your model weights
# Assumes this file is in 'detection/' and the model is in 'detection/models/'
# Get the directory of the current file (ai_service.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'best.pt')

# 2. Load the YOLO model once when the Django server starts
# This saves time by not loading the model on every request.
try:
    print(f"Loading YOLOv8 Model from: {MODEL_PATH}")
    EGG_DETECTOR = YOLO(MODEL_PATH)
    print("YOLOv8 Model Loaded Successfully.")
except Exception as e:
    print(f"Error loading YOLOv8 model: {e}")
    EGG_DETECTOR = None # Set to None if loading fails

# Define your class labels based on your Roboflow project (e.g., v1: 1065)
# Assuming class 0 is 'fertile' and class 1 is 'infertile'
# You may need to verify this order from your data.yaml file!
CLASS_LABELS = {0: 'fertile', 1: 'infertile'} 


def analyze_egg_fertility(image_path):
    """
    Runs the YOLOv8 model on a given local image file path.

    :param image_path: Local path to the uploaded image file.
    :return: A dictionary containing the analysis result.
    """
    if EGG_DETECTOR is None:
        return {'fertile': False, 'confidence': 0.0, 'status': 'Error: Model not loaded'}

    try:
        # Run the model. YOLO can read the image directly from the path.
        # conf=0.5: only show detections with >50% confidence
        results = EGG_DETECTOR.predict(source=image_path, conf=0.5, iou=0.5, verbose=False)
        
        # --- Post-processing Logic ---
        
        # We process only the first image in the batch (results[0])
        r = results[0]
        
        # Check if any objects were detected
        if r.boxes and len(r.boxes.conf) > 0:
            best_confidence = 0.0
            best_class = 'infertile'

            # Iterate through all detected boxes
            for box in r.boxes:
                confidence = float(box.conf.item())
                class_id = int(box.cls.item())
                
                # We are looking for the highest confidence overall
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_class = CLASS_LABELS.get(class_id, 'unknown')
            
            # Final decision is based on the highest confidence class
            is_fertile = (best_class == 'fertile')
            
            return {
                'fertile': is_fertile,
                'confidence': round(best_confidence, 4),
                'status': 'Analysis Complete'
            }

        else:
            # No high-confidence detection found
            return {'fertile': False, 'confidence': 0.0, 'status': 'No object detected above threshold'}

    except Exception as e:
        return {'fertile': False, 'confidence': 0.0, 'status': f'Inference Error: {e}'}