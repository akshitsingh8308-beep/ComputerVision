"""
Object Detection Module using OpenCV.
Implements detection using Cascade Classifiers and edge detection methods.
"""

import cv2
import numpy as np
from pathlib import Path


class ObjectDetector:
    """
    A comprehensive object detection class using various OpenCV methods.
    Supports face detection, vehicle detection, and general object detection.
    """
    
    def __init__(self, confidence_threshold=0.5, nms_threshold=0.4):
        """
        Initialize the object detector.
        
        Args:
            confidence_threshold (float): Minimum confidence for detection (0-1)
            nms_threshold (float): Non-maximum suppression threshold
        """
        self.confidence_threshold = confidence_threshold
        self.nms_threshold = nms_threshold
        
        # Load cascade classifiers
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.car_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_car.xml'
        )
        
        # Initialize background subtraction for video frame difference
        self.backSub = cv2.createBackgroundSubtractorMOG2(
            history=500, 
            varThreshold=16, 
            detectShadows=True
        )
    
    def detect_faces(self, image, scale_factor=1.1, min_neighbors=5):
        """
        Detect faces in an image using Haar Cascade classifier.
        
        Args:
            image (np.ndarray): Input image
            scale_factor (float): Scale factor for image pyramid
            min_neighbors (int): Minimum neighbors for detection robustness
        
        Returns:
            list: Rectangle coordinates of detected faces [(x, y, w, h), ...]
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=scale_factor,
            minNeighbors=min_neighbors,
            minSize=(30, 30),
            maxSize=(300, 300)
        )
        
        return faces
    
    def detect_cars(self, image, scale_factor=1.05, min_neighbors=3):
        """
        Detect vehicles in an image using Haar Cascade classifier.
        
        Args:
            image (np.ndarray): Input image
            scale_factor (float): Scale factor for image pyramid
            min_neighbors (int): Minimum neighbors for detection robustness
        
        Returns:
            list: Rectangle coordinates of detected cars [(x, y, w, h), ...]
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        cars = self.car_cascade.detectMultiScale(
            gray,
            scaleFactor=scale_factor,
            minNeighbors=min_neighbors,
            minSize=(40, 40),
            maxSize=(200, 200)
        )
        
        return cars
    
    def detect_edges_canny(self, image, threshold1=100, threshold2=200):
        """
        Detect edges in an image using Canny edge detector.
        Useful for detecting objects with clear boundaries.
        
        Args:
            image (np.ndarray): Input image
            threshold1 (int): Lower threshold for edge detection
            threshold2 (int): Upper threshold for edge detection
        
        Returns:
            np.ndarray: Binary image with detected edges
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 1.5)
        
        # Apply Canny edge detection
        edges = cv2.Canny(blurred, threshold1, threshold2)
        
        return edges
    
    def detect_contours(self, image, min_area=500):
        """
        Detect contours (object boundaries) in an image.
        
        Args:
            image (np.ndarray): Input image
            min_area (int): Minimum contour area to consider
        
        Returns:
            list: Contours detected in the image
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        # Apply morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter by area
        filtered_contours = [
            cnt for cnt in contours if cv2.contourArea(cnt) > min_area
        ]
        
        return filtered_contours
    
    def detect_motion(self, frame, history=500, var_threshold=16):
        """
        Detect moving objects in a frame using background subtraction.
        
        Args:
            frame (np.ndarray): Input frame
            history (int): Number of frames to consider for background modeling
            var_threshold (int): Variance threshold for background subtraction
        
        Returns:
            np.ndarray: Foreground mask highlighting moving objects
        """
        fg_mask = self.backSub.apply(frame)
        
        # Apply morphological operations to clean up the mask
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        
        return fg_mask
    
    def draw_detections(self, image, detections, detection_type='face', 
                       color=(0, 255, 0), thickness=2, confidence_scores=None):
        """
        Draw bounding boxes around detected objects on the image.
        
        Args:
            image (np.ndarray): Input image
            detections (list): List of detection rectangles [(x, y, w, h), ...]
            detection_type (str): Type of detection for labeling
            color (tuple): RGB color for bounding boxes
            thickness (int): Thickness of bounding box lines
            confidence_scores (list): Optional confidence scores for each detection
        
        Returns:
            np.ndarray: Image with drawn detections
        """
        output_image = image.copy()
        
        for idx, (x, y, w, h) in enumerate(detections):
            # Draw rectangle
            cv2.rectangle(output_image, (x, y), (x + w, y + h), color, thickness)
            
            # Add label with optional confidence
            label = f"{detection_type.capitalize()}"
            if confidence_scores and idx < len(confidence_scores):
                label += f": {confidence_scores[idx]:.2f}"
            
            # Add label background
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.6
            font_thickness = 1
            
            (text_width, text_height), _ = cv2.getTextSize(label, font, font_scale, font_thickness)
            
            # Draw filled rectangle for text background
            cv2.rectangle(output_image, 
                         (x, y - text_height - 10),
                         (x + text_width, y),
                         color, -1)
            
            # Put text
            cv2.putText(output_image, label, 
                       (x, y - 5),
                       font, font_scale,
                       (255, 255, 255), font_thickness)
        
        return output_image
    
    def draw_contours(self, image, contours, color=(0, 255, 0), thickness=2):
        """
        Draw detected contours on the image.
        
        Args:
            image (np.ndarray): Input image
            contours (list): List of contours to draw
            color (tuple): RGB color for contours
            thickness (int): Thickness of contour lines
        
        Returns:
            np.ndarray: Image with drawn contours
        """
        output_image = image.copy()
        cv2.drawContours(output_image, contours, -1, color, thickness)
        return output_image
    
    def get_detection_statistics(self, detections):
        """
        Calculate statistics about detections.
        
        Args:
            detections (list): List of detection rectangles
        
        Returns:
            dict: Statistics including count, total area, average size, etc.
        """
        if not detections.size:
            return {
                'count': 0,
                'total_area': 0,
                'average_area': 0,
                'average_width': 0,
                'average_height': 0
            }
        
        areas = [w * h for (x, y, w, h) in detections]
        widths = [w for (x, y, w, h) in detections]
        heights = [h for (x, y, w, h) in detections]
        
        return {
            'count': len(detections),
            'total_area': sum(areas),
            'average_area': np.mean(areas) if areas else 0,
            'average_width': np.mean(widths) if widths else 0,
            'average_height': np.mean(heights) if heights else 0,
            'min_area': min(areas) if areas else 0,
            'max_area': max(areas) if areas else 0,
        }
