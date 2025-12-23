# YOLOX Models

This directory contains the YOLOX pre-trained models and repository.

## Available Models

| Model | Parameters | Input Size | mAP | FPS (V100) | Use Case |
|-------|-----------|------------|-----|------------|----------|
| YOLOX-Nano | 0.91M | 416x416 | 25.8 | - | Edge devices, real-time on CPU |
| YOLOX-S | 9.0M | 640x640 | 40.5 | 102 | **Recommended for this project** |
| YOLOX-M | 25.3M | 640x640 | 46.9 | 81 | Higher accuracy needs |
| YOLOX-L | 54.2M | 640x640 | 49.7 | 69 | High accuracy |
| YOLOX-X | 99.1M | 640x640 | 51.1 | 58 | Maximum accuracy |

## Download

Run the download script:

```bash
bash download_model.sh
```

This will:
1. Clone the YOLOX repository from GitHub
2. Install YOLOX package
3. Download pre-trained models (yolox_nano.pth, yolox_s.pth)

## Model Selection

Edit `.env` file to change the model:

```bash
# For fastest inference (CPU-friendly)
MODEL_TYPE=yolox-nano
MODEL_PATH=models/yolox_nano.pth

# For balanced performance (recommended)
MODEL_TYPE=yolox-s
MODEL_PATH=models/yolox_s.pth

# For higher accuracy
MODEL_TYPE=yolox-m
MODEL_PATH=models/yolox_m.pth
```

## COCO Classes

YOLOX is trained on COCO dataset with 80 object classes:
- person, bicycle, car, motorcycle, airplane, bus, train, truck, boat
- traffic light, fire hydrant, stop sign, parking meter, bench
- bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe
- backpack, umbrella, handbag, tie, suitcase, frisbee, skis, snowboard
- sports ball, kite, baseball bat, baseball glove, skateboard, surfboard
- tennis racket, bottle, wine glass, cup, fork, knife, spoon, bowl
- banana, apple, sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake
- chair, couch, potted plant, bed, dining table, toilet, tv, laptop, mouse
- remote, keyboard, cell phone, microwave, oven, toaster, sink, refrigerator
- book, clock, vase, scissors, teddy bear, hair drier, toothbrush

## References

- YOLOX GitHub: https://github.com/Megvii-BaseDetection/YOLOX
- Paper: https://arxiv.org/abs/2107.08430
