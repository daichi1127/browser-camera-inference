import torch
import numpy as np
import time
from typing import List, Tuple, Dict
import sys
import os

# YOLOXリポジトリのパスを追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../models/YOLOX'))

from yolox.exp import get_exp
from yolox.utils import postprocess
from yolox.data.data_augment import ValTransform

import config


class YOLOXInferenceEngine:
    """
    YOLOX推論エンジン

    YOLOXモデルをロードし、画像から物体検出を実行するクラス
    """

    def __init__(
        self,
        model_path: str = None,
        model_type: str = None,
        device: str = None,
        conf_thresh: float = None,
        nms_thresh: float = None
    ):
        """
        初期化

        Args:
            model_path: モデルファイルのパス (.pth)
            model_type: モデルタイプ (yolox-nano, yolox-s, yolox-m, yolox-l, yolox-x)
            device: デバイス ('cpu' or 'cuda')
            conf_thresh: 信頼度閾値
            nms_thresh: NMS閾値
        """
        # デフォルト値はconfig.pyから取得
        self.model_path = model_path or config.MODEL_PATH
        self.model_type = model_type or config.MODEL_TYPE
        self.device = torch.device(device or config.DEVICE)
        self.conf_thresh = conf_thresh or config.CONFIDENCE_THRESHOLD
        self.nms_thresh = nms_thresh or config.NMS_THRESHOLD

        print(f"Initializing YOLOX Inference Engine...")
        print(f"  Model: {self.model_type}")
        print(f"  Path: {self.model_path}")
        print(f"  Device: {self.device}")
        print(f"  Confidence Threshold: {self.conf_thresh}")
        print(f"  NMS Threshold: {self.nms_thresh}")

        # モデルロード
        self._load_model()

        print(f"YOLOX Inference Engine initialized successfully!")

    def _load_model(self):
        """モデルをロードして初期化"""
        # Experimentオブジェクトの取得
        self.exp = get_exp(None, self.model_type)
        self.model = self.exp.get_model()
        self.model.eval()

        # 学習済み重みのロード
        print(f"Loading checkpoint from {self.model_path}...")
        checkpoint = torch.load(self.model_path, map_location="cpu")
        self.model.load_state_dict(checkpoint["model"])
        self.model.to(self.device)

        # 前処理の準備
        self.preproc = ValTransform(legacy=False)
        self.input_size = self.exp.test_size  # (640, 640) for yolox-s

        # FP16推論（CUDA利用時のみ）
        if self.device.type == 'cuda':
            self.model.half()  # FP16
            print("Using FP16 inference on CUDA")

    def predict(self, image: np.ndarray) -> Tuple[List[Dict], float]:
        """
        推論実行

        Args:
            image: BGR numpy array (H, W, 3)

        Returns:
            detections: [{'class': str, 'confidence': float, 'bbox': [x1, y1, x2, y2]}, ...]
            inference_time: 推論時間（ミリ秒）
        """
        start_time = time.time()

        # 入力画像のサイズ保存（後処理で使用）
        orig_height, orig_width = image.shape[:2]

        # 前処理
        img, ratio = self.preproc(image, None, self.input_size)

        # ratioをスカラーに変換（配列の場合）
        if isinstance(ratio, np.ndarray):
            # ratioが配列の場合、実際のスケール比率を計算
            ratio = min(self.input_size[0] / orig_height, self.input_size[1] / orig_width)
        elif isinstance(ratio, (tuple, list)):
            ratio = ratio[0]

        img = torch.from_numpy(img).unsqueeze(0).float().to(self.device)

        # FP16変換（CUDA利用時）
        if self.device.type == 'cuda':
            img = img.half()

        # 推論
        with torch.no_grad():
            outputs = self.model(img)
            outputs = postprocess(
                outputs,
                self.exp.num_classes,
                self.conf_thresh,
                self.nms_thresh
            )

        # 後処理
        detections = []
        if outputs[0] is not None:
            output = outputs[0].cpu().numpy()

            # バウンディングボックスを元の画像サイズにスケール
            bboxes = output[:, 0:4] / ratio

            # YOLOXの出力形式に応じて処理
            # 形式: [x1, y1, x2, y2, obj_conf, cls_conf, cls_id] (7列)
            # または: [x1, y1, x2, y2, score, cls_id] (6列)
            if output.shape[1] >= 7:
                scores = output[:, 4] * output[:, 5]
                cls_ids = output[:, 6]
            elif output.shape[1] == 6:
                scores = output[:, 4]
                cls_ids = output[:, 5]
            else:
                # フォールバック: 最後の列をクラスID、その前をスコアとする
                scores = output[:, -2]
                cls_ids = output[:, -1]

            for bbox, cls_id, score in zip(bboxes, cls_ids, scores):
                x1, y1, x2, y2 = bbox

                # 画像境界内にクリップ
                x1 = max(0, min(x1, orig_width))
                y1 = max(0, min(y1, orig_height))
                x2 = max(0, min(x2, orig_width))
                y2 = max(0, min(y2, orig_height))

                detections.append({
                    'class': config.COCO_CLASSES[int(cls_id)],
                    'class_id': int(cls_id),
                    'confidence': float(score),
                    'bbox': [float(x1), float(y1), float(x2), float(y2)]
                })

        inference_time = (time.time() - start_time) * 1000  # ms

        return detections, inference_time

    def warmup(self, num_iterations: int = 3):
        """
        ウォームアップ（最初の推論は遅いため）

        Args:
            num_iterations: ウォームアップ反復回数
        """
        print(f"Warming up model ({num_iterations} iterations)...")
        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)

        for i in range(num_iterations):
            _, inference_time = self.predict(dummy_image)
            print(f"  Iteration {i+1}/{num_iterations}: {inference_time:.1f}ms")

        print("Warmup complete!")
