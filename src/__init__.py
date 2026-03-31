"""
Object Detection using OpenCV
A comprehensive computer vision project demonstrating multiple object detection techniques.
"""

__version__ = "1.0.0"
__author__ = "Computer Vision Development Team"
__description__ = "Real-time object detection using OpenCV"

from src.detector import ObjectDetector
from src import utils

__all__ = ['ObjectDetector', 'utils']
