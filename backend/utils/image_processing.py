import base64
import cv2
import numpy as np
from typing import Tuple

def decode_base64_image(base64_string: str) -> np.ndarray:
    """
    Base64文字列をnumpy配列に変換

    Args:
        base64_string: Base64エンコードされた画像文字列
                      (data:image/jpeg;base64,... 形式も対応)

    Returns:
        BGR形式のnumpy配列 (H, W, 3)
    """
    # data:image/jpeg;base64, プレフィックスを削除
    if ',' in base64_string:
        base64_string = base64_string.split(',')[1]

    # Base64デコード
    img_data = base64.b64decode(base64_string)
    nparr = np.frombuffer(img_data, np.uint8)

    # 画像デコード
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError("Failed to decode image from base64 string")

    return img


def encode_image_to_base64(image: np.ndarray, quality: int = 85) -> str:
    """
    numpy配列をBase64文字列に変換

    Args:
        image: BGR形式のnumpy配列 (H, W, 3)
        quality: JPEG圧縮品質 (1-100, デフォルト: 85)

    Returns:
        data:image/jpeg;base64,... 形式の文字列
    """
    # JPEG圧縮
    encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    _, buffer = cv2.imencode('.jpg', image, encode_params)

    # Base64エンコード
    img_str = base64.b64encode(buffer).decode('utf-8')

    return f"data:image/jpeg;base64,{img_str}"


def resize_image(image: np.ndarray, max_width: int = 640, max_height: int = 480) -> Tuple[np.ndarray, float]:
    """
    画像をリサイズ（アスペクト比維持）

    Args:
        image: 入力画像
        max_width: 最大幅
        max_height: 最大高さ

    Returns:
        (リサイズ後の画像, スケール比率)
    """
    h, w = image.shape[:2]

    # スケール比率計算
    scale = min(max_width / w, max_height / h)

    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        return resized, scale
    else:
        return image, 1.0
