# Quick Start Guide

## Installation (2 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Verify installation
python setup.py
```

## First Run (1 minute)

```bash
# Run demo with sample image
python src/main.py --demo
```

This will:
- Generate a sample image with shapes
- Run all detection methods
- Save results to `results/` directory
- Display statistics

## Common Tasks

### Detect faces in an image
```bash
python src/main.py --image data/your_photo.jpg --detect face
```

### Detect multiple objects
```bash
python src/main.py --image data/photo.jpg --detect face car edges contours
```

### Process a video
```bash
python src/main.py --video data/video.mp4 --detect face
```

### Save to custom directory
```bash
python src/main.py --image data/photo.jpg --output my_results/
```

## File Organization

```
data/              ← Put your images and videos here
results/           ← Detection results saved here
src/main.py        ← Main program
README.md          ← Full documentation
PROJECT_REPORT.md  ← Detailed technical report
```

## Troubleshooting

**"Module not found" error**
```bash
pip install -r requirements.txt
```

**"No detections found"**
- Ensure image has good lighting
- Try `--demo` first
- Check image quality

**Slow performance**
- Reduce image resolution
- Try `--detect face` only
- Check CPU usage

## Next Steps

1. Read [README.md](README.md) for full documentation
2. Check [PROJECT_REPORT.md](PROJECT_REPORT.md) for technical details
3. Experiment with different images
4. Modify `config/config.py` for custom settings
5. Add your own detection methods to `src/detector.py`
