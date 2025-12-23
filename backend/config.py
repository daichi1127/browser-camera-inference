import os
from dotenv import load_dotenv

load_dotenv()

# Server settings
PORT = int(os.getenv('PORT', 5000))
DEBUG = os.getenv('DEBUG', 'False') == 'True'
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')

# Model settings
MODEL_PATH = os.getenv('MODEL_PATH', 'models/yolox_s.pth')
MODEL_TYPE = os.getenv('MODEL_TYPE', 'yolox-s')  # yolox-nano, yolox-s, yolox-m, yolox-l, yolox-x
DEVICE = os.getenv('DEVICE', 'cpu')  # cpu or cuda
CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', 0.5))
NMS_THRESHOLD = float(os.getenv('NMS_THRESHOLD', 0.45))

# SageMaker settings (Phase 3)
USE_SAGEMAKER = os.getenv('USE_SAGEMAKER', 'False') == 'True'
SAGEMAKER_ENDPOINT = os.getenv('SAGEMAKER_ENDPOINT', '')

# COCO class names (80 classes)
COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat",
    "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
    "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack",
    "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball",
    "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket",
    "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
    "couch", "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
    "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
    "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier",
    "toothbrush"
]
