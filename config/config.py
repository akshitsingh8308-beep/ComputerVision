"""
Configuration settings for the Object Detection project.
"""

# Model Configuration
MODEL_CONFIG = {
    'cascade_classifier_path': 'config/haarcascade_frontalface_default.xml',
    'yolo_config_path': 'config/yolov3.cfg',
    'yolo_weights_path': 'config/yolov3.weights',
    'yolo_names_path': 'config/coco.names',
    'confidence_threshold': 0.5,
    'nms_threshold': 0.4,
}

# Detection Parameters
DEFAULT_CONFIDENCE = 0.5
NMS_THRESHOLD = 0.4
DRAW_BOUNDING_BOX = True
DRAW_LABELS = True
DRAW_CONFIDENCE = True

# Color scheme for visualization (BGR format - OpenCV uses BGR)
COLORS = {
    'bounding_box': (0, 255, 0),      # Green
    'text': (255, 255, 255),           # White
    'background': (0, 0, 0),           # Black
    'high_confidence': (0, 255, 0),    # Green for high confidence
    'medium_confidence': (0, 165, 255), # Orange for medium confidence
    'low_confidence': (0, 0, 255),     # Red for low confidence
}

# Paths
PATHS = {
    'data_dir': 'data/',
    'results_dir': 'results/',
    'models_dir': 'models/',
    'config_dir': 'config/',
}

# Detection modes
DETECTION_MODE = {
    'FACE': 'face',
    'OBJECT': 'object',
    'CAR': 'car',
}

# Input/Output settings
INPUT_FORMATS = ['jpg', 'jpeg', 'png', 'bmp', 'mp4', 'avi', 'mov']
OUTPUT_FORMAT = 'jpg'
RESIZE_WIDTH = 800
RESIZE_HEIGHT = 600
