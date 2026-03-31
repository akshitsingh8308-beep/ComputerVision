"""
Utility functions for the object detection project.
"""

import cv2
import numpy as np
from pathlib import Path
import os


def load_image(image_path, resize=None):
    """
    Load an image from file.
    
    Args:
        image_path (str): Path to the image file
        resize (tuple): Optional resize dimensions (width, height)
    
    Returns:
        np.ndarray: Loaded image or None if loading failed
    """
    if not os.path.exists(image_path):
        print(f"Error: Image file not found at {image_path}")
        return None
    
    image = cv2.imread(image_path)
    
    if image is None:
        print(f"Error: Unable to load image from {image_path}")
        return None
    
    if resize:
        image = cv2.resize(image, resize)
    
    return image


def save_image(image, output_path):
    """
    Save an image to file.
    
    Args:
        image (np.ndarray): Image to save
        output_path (str): Path where to save the image
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, image)
        print(f"Image saved successfully to {output_path}")
        return True
    except Exception as e:
        print(f"Error saving image: {e}")
        return False


def load_video(video_path):
    """
    Create a video capture object from a video file.
    
    Args:
        video_path (str): Path to the video file
    
    Returns:
        cv2.VideoCapture: Video capture object or None if failed
    """
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at {video_path}")
        return None
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Unable to open video from {video_path}")
        return None
    
    return cap


def create_video_writer(output_path, fps, frame_size):
    """
    Create a video writer object.
    
    Args:
        output_path (str): Path for output video file
        fps (float): Frames per second
        frame_size (tuple): Frame size (width, height)
    
    Returns:
        cv2.VideoWriter: Video writer object
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(output_path, fourcc, fps, frame_size)
    
    return writer


def resize_image(image, max_width=800, max_height=600):
    """
    Resize image while maintaining aspect ratio.
    
    Args:
        image (np.ndarray): Input image
        max_width (int): Maximum width
        max_height (int): Maximum height
    
    Returns:
        np.ndarray: Resized image
    """
    height, width = image.shape[:2]
    
    # Calculate scaling factor
    scale = min(max_width / width, max_height / height, 1.0)
    
    new_width = int(width * scale)
    new_height = int(height * scale)
    
    return cv2.resize(image, (new_width, new_height))


def draw_info_panel(image, info_dict, position=(10, 30), font_scale=0.6):
    """
    Draw an information panel on the image.
    
    Args:
        image (np.ndarray): Input image
        info_dict (dict): Dictionary of information to display
        position (tuple): Starting position for the panel
        font_scale (float): Font scale for text
    
    Returns:
        np.ndarray: Image with info panel
    """
    output_image = image.copy()
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_color = (255, 255, 255)  # White text
    bg_color = (0, 0, 0)  # Black background
    thickness = 1
    line_height = 25
    
    x, y = position
    
    for key, value in info_dict.items():
        text = f"{key}: {value}"
        cv2.putText(output_image, text, (x, y), font, font_scale, 
                   font_color, thickness)
        y += line_height
    
    return output_image


def calculate_iou(box1, box2):
    """
    Calculate Intersection over Union (IoU) for two bounding boxes.
    
    Args:
        box1 (tuple): Bounding box as (x1, y1, x2, y2)
        box2 (tuple): Bounding box as (x1, y1, x2, y2)
    
    Returns:
        float: IoU value between 0 and 1
    """
    x1_min, y1_min, x1_max, y1_max = box1
    x2_min, y2_min, x2_max, y2_max = box2
    
    # Calculate intersection area
    inter_xmin = max(x1_min, x2_min)
    inter_ymin = max(y1_min, y2_min)
    inter_xmax = min(x1_max, x2_max)
    inter_ymax = min(y1_max, y2_max)
    
    if inter_xmax < inter_xmin or inter_ymax < inter_ymin:
        return 0.0
    
    inter_area = (inter_xmax - inter_xmin) * (inter_ymax - inter_ymin)
    
    # Calculate union area
    box1_area = (x1_max - x1_min) * (y1_max - y1_min)
    box2_area = (x2_max - x2_min) * (y2_max - y2_min)
    union_area = box1_area + box2_area - inter_area
    
    if union_area == 0:
        return 0.0
    
    return inter_area / union_area


def non_maximum_suppression(detections, scores, iou_threshold=0.4):
    """
    Apply Non-Maximum Suppression to remove duplicate detections.
    
    Args:
        detections (list): List of bounding boxes as (x1, y1, x2, y2)
        scores (list): Confidence scores for each detection
        iou_threshold (float): IOU threshold for considering boxes as duplicates
    
    Returns:
        list: Indices of boxes to keep after NMS
    """
    if len(detections) == 0:
        return []
    
    # Sort by score in descending order
    indices = np.argsort(scores)[::-1]
    keep = []
    
    while len(indices) > 0:
        current = indices[0]
        keep.append(current)
        
        if len(indices) == 1:
            break
        
        # Calculate IoU with remaining boxes
        current_box = detections[current]
        remaining_boxes = [detections[i] for i in indices[1:]]
        
        ious = [calculate_iou(current_box, box) for box in remaining_boxes]
        
        # Keep only boxes with low IoU
        indices = indices[1:][np.array(ious) <= iou_threshold]
    
    return keep


def create_sample_image(width=640, height=480):
    """
    Create a sample image for testing.
    
    Args:
        width (int): Image width
        height (int): Image height
    
    Returns:
        np.ndarray: Sample image
    """
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Draw some shapes
    cv2.rectangle(image, (50, 50), (200, 200), (0, 255, 0), -1)  # Green rectangle
    cv2.circle(image, (400, 200), 50, (0, 0, 255), -1)  # Red circle
    cv2.ellipse(image, (300, 350), (100, 50), 45, 0, 360, (255, 0, 0), -1)  # Blue ellipse
    
    # Add text
    cv2.putText(image, "Sample Image", (250, 450), cv2.FONT_HERSHEY_SIMPLEX, 
               1, (255, 255, 255), 2)
    
    return image


def get_file_list(directory, extensions=None):
    """
    Get list of files in a directory with specific extensions.
    
    Args:
        directory (str): Directory path
        extensions (list): List of file extensions to filter (e.g., ['jpg', 'png'])
    
    Returns:
        list: List of file paths
    """
    if not os.path.exists(directory):
        return []
    
    files = []
    for file in os.listdir(directory):
        if extensions:
            if any(file.lower().endswith(ext) for ext in extensions):
                files.append(os.path.join(directory, file))
        else:
            files.append(os.path.join(directory, file))
    
    return sorted(files)
