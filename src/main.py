"""
Main script for Object Detection project.
Demonstrates various object detection techniques using OpenCV.
"""

import cv2
import argparse
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.detector import ObjectDetector
from src.utils import (
    load_image, save_image, load_video, create_video_writer,
    resize_image, draw_info_panel, get_file_list, create_sample_image
)
from config.config import COLORS, PATHS


def detect_on_image(image_path, output_path='results/', detection_types=['face', 'edges', 'contours']):
    """
    Perform detection on a single image.
    
    Args:
        image_path (str): Path to input image
        output_path (str): Path to save output
        detection_types (list): Types of detection to perform
    """
    print(f"\n{'='*60}")
    print(f"Processing image: {image_path}")
    print(f"{'='*60}")
    
    # Load image
    image = load_image(image_path)
    if image is None:
        return
    
    print(f"Image shape: {image.shape}")
    
    # Resize if needed
    image = resize_image(image, max_width=800, max_height=600)
    
    # Initialize detector
    detector = ObjectDetector()
    
    # Perform detections
    results = {}
    
    if 'face' in detection_types:
        print("Detecting faces...")
        faces = detector.detect_faces(image)
        results['face'] = faces
        stats = detector.get_detection_statistics(faces)
        print(f"  Faces found: {stats['count']}")
        print(f"  Average face size: {stats['average_width']:.0f}x{stats['average_height']:.0f}")
    
    if 'car' in detection_types:
        print("Detecting cars...")
        cars = detector.detect_cars(image)
        results['car'] = cars
        stats = detector.get_detection_statistics(cars)
        print(f"  Cars found: {stats['count']}")
    
    if 'edges' in detection_types:
        print("Detecting edges...")
        edges = detector.detect_edges_canny(image)
        results['edges'] = edges
    
    if 'contours' in detection_types:
        print("Detecting contours...")
        contours = detector.detect_contours(image, min_area=200)
        results['contours'] = contours
        print(f"  Contours found: {len(contours)}")
    
    # Draw results on image
    output_image = image.copy()
    
    if 'face' in detection_types and 'face' in results:
        output_image = detector.draw_detections(
            output_image, results['face'], 
            detection_type='Face',
            color=COLORS['high_confidence']
        )
    
    if 'car' in detection_types and 'car' in results:
        output_image = detector.draw_detections(
            output_image, results['car'],
            detection_type='Car',
            color=COLORS['medium_confidence']
        )
    
    if 'contours' in detection_types and 'contours' in results:
        output_image = detector.draw_contours(
            output_image, results['contours'],
            color=COLORS['low_confidence']
        )
    
    # Add info panel
    info = {
        'Faces': len(results.get('face', [])),
        'Cars': len(results.get('car', [])),
        'Contours': len(results.get('contours', []))
    }
    output_image = draw_info_panel(output_image, info)
    
    # Save output
    os.makedirs(output_path, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(image_path))[0]
    output_file = os.path.join(output_path, f"{base_name}_detected.jpg")
    
    save_image(output_image, output_file)
    
    # Also save edge detection if available
    if 'edges' in results:
        edges_file = os.path.join(output_path, f"{base_name}_edges.jpg")
        cv2.imwrite(edges_file, results['edges'])
        print(f"Edge detection saved to: {edges_file}")
    
    print(f"\nDetection results:")
    for detection_type, detections in results.items():
        if detection_type not in ['edges']:
            print(f"  {detection_type}: {len(detections) if hasattr(detections, '__len__') else 'N/A'}")


def detect_on_video(video_path, output_path='results/', detection_types=['face', 'edges']):
    """
    Perform detection on a video file.
    
    Args:
        video_path (str): Path to input video
        output_path (str): Path to save output
        detection_types (list): Types of detection to perform
    """
    print(f"\n{'='*60}")
    print(f"Processing video: {video_path}")
    print(f"{'='*60}")
    
    # Load video
    cap = load_video(video_path)
    if cap is None:
        return
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"Video properties:")
    print(f"  FPS: {fps}")
    print(f"  Resolution: {width}x{height}")
    print(f"  Total frames: {total_frames}")
    
    # Create output video writer
    os.makedirs(output_path, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(video_path))[0]
    output_file = os.path.join(output_path, f"{base_name}_detected.mp4")
    
    writer = create_video_writer(output_file, fps, (width, height))
    
    # Initialize detector
    detector = ObjectDetector()
    
    # Process frames
    frame_count = 0
    face_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Detect faces
        faces = detector.detect_faces(frame)
        face_count += len(faces)
        
        # Draw detections
        output_frame = detector.draw_detections(
            frame, faces,
            detection_type='Face',
            color=COLORS['high_confidence']
        )
        
        # Add frame information
        info = {
            'Frame': frame_count,
            'Faces': len(faces)
        }
        output_frame = draw_info_panel(output_frame, info)
        
        # Write frame
        writer.write(output_frame)
        
        # Print progress
        if frame_count % 30 == 0:
            print(f"  Processed {frame_count}/{total_frames} frames...")
    
    # Release resources
    cap.release()
    writer.release()
    
    print(f"\nVideo processing complete!")
    print(f"  Total frames processed: {frame_count}")
    print(f"  Total faces detected: {face_count}")
    print(f"  Output saved to: {output_file}")


def demo_with_sample_image():
    """
    Run a demonstration using a sample generated image.
    """
    print(f"\n{'='*60}")
    print("Running demo with sample image")
    print(f"{'='*60}")
    
    # Create sample image
    sample_image = create_sample_image(640, 480)
    
    print("Sample image created (640x480)")
    print("  - Green rectangle")
    print("  - Red circle")
    print("  - Blue ellipse")
    
    # Save sample image
    os.makedirs(PATHS['data_dir'], exist_ok=True)
    sample_path = os.path.join(PATHS['data_dir'], 'sample.jpg')
    cv2.imwrite(sample_path, sample_image)
    print(f"Sample image saved to: {sample_path}")
    
    # Perform detection
    detector = ObjectDetector()
    
    # Detect edges
    edges = detector.detect_edges_canny(sample_image)
    
    # Detect contours
    contours = detector.detect_contours(sample_image, min_area=100)
    
    # Draw results
    output_image = detector.draw_contours(sample_image, contours)
    
    # Add info
    info = {
        'Contours': len(contours),
        'Demo': 'Sample Image'
    }
    output_image = draw_info_panel(output_image, info)
    
    # Save results
    os.makedirs(PATHS['results_dir'], exist_ok=True)
    result_path = os.path.join(PATHS['results_dir'], 'sample_detected.jpg')
    save_image(output_image, result_path)
    
    print(f"Results saved to: {result_path}")


def main():
    """
    Main function with command line interface.
    """
    parser = argparse.ArgumentParser(
        description='Object Detection using OpenCV',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Detect faces in an image
  python src/main.py --image data/test.jpg --detect face
  
  # Detect multiple objects in an image
  python src/main.py --image data/test.jpg --detect face car edges
  
  # Detect objects in a video
  python src/main.py --video data/test.mp4 --detect face
  
  # Run demo
  python src/main.py --demo
        """
    )
    
    parser.add_argument('--image', type=str, help='Path to input image')
    parser.add_argument('--video', type=str, help='Path to input video')
    parser.add_argument('--detect', nargs='+', default=['face', 'edges', 'contours'],
                       help='Detection types: face, car, edges, contours')
    parser.add_argument('--output', type=str, default='results/',
                       help='Output directory for results')
    parser.add_argument('--demo', action='store_true',
                       help='Run demo with sample image')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output, exist_ok=True)
    
    if args.demo:
        demo_with_sample_image()
    elif args.image:
        detect_on_image(args.image, args.output, args.detect)
    elif args.video:
        detect_on_video(args.video, args.output, args.detect)
    else:
        # Default: run demo
        print("No input specified. Running demo...")
        demo_with_sample_image()


if __name__ == '__main__':
    main()
