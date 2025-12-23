import os
import sys

# プロジェクトルートをPythonパスに追加
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, send_from_directory
from flask_socketio import SocketIO, emit
from models.yolox_inference import YOLOXInferenceEngine
from utils.image_processing import decode_base64_image
from utils.logger import setup_logger
import config

# ロガー設定
logger = setup_logger("INFO" if not config.DEBUG else "DEBUG")

# Flaskアプリ初期化
app = Flask(__name__,
            static_folder='../frontend',
            template_folder='../frontend')
app.config['SECRET_KEY'] = config.SECRET_KEY

# Socket.IO初期化（CORS許可）
socketio = SocketIO(app,
                    cors_allowed_origins="*",
                    async_mode='threading',
                    ping_timeout=60,
                    ping_interval=25)

# グローバル推論エンジン
inference_engine = None


@app.route('/')
def index():
    """メインページ"""
    return render_template('index.html')


@app.route('/css/<path:path>')
def send_css(path):
    """CSS配信"""
    return send_from_directory('../frontend/css', path)


@app.route('/js/<path:path>')
def send_js(path):
    """JavaScript配信"""
    return send_from_directory('../frontend/js', path)


@socketio.on('connect')
def handle_connect():
    """クライアント接続時"""
    logger.info(f"Client connected: {request.sid if 'request' in dir() else 'unknown'}")
    emit('connection_status', {'status': 'connected'})


@socketio.on('disconnect')
def handle_disconnect():
    """クライアント切断時"""
    logger.info(f"Client disconnected: {request.sid if 'request' in dir() else 'unknown'}")


@socketio.on('frame')
def handle_frame(data):
    """
    フレーム受信・推論・結果返送

    Args:
        data: {'image': base64_string, 'timestamp': int}
    """
    try:
        # Base64デコード
        image = decode_base64_image(data['image'])
        logger.debug(f"Received frame: {image.shape}")

        # YOLOX推論
        detections, inference_time = inference_engine.predict(image)

        logger.debug(f"Detected {len(detections)} objects in {inference_time:.1f}ms")

        # 結果返送
        emit('detections', {
            'detections': detections,
            'inference_time': round(inference_time, 2),
            'timestamp': data.get('timestamp'),
            'frame_shape': {
                'height': image.shape[0],
                'width': image.shape[1]
            }
        })

    except Exception as e:
        logger.error(f"Inference error: {e}", exc_info=True)
        emit('error', {'message': str(e)})


@socketio.on('ping')
def handle_ping(data):
    """Ping/Pongテスト"""
    emit('pong', data)


def initialize_inference_engine():
    """推論エンジンの初期化"""
    global inference_engine

    logger.info("Initializing YOLOX Inference Engine...")

    try:
        inference_engine = YOLOXInferenceEngine(
            model_path=config.MODEL_PATH,
            model_type=config.MODEL_TYPE,
            device=config.DEVICE,
            conf_thresh=config.CONFIDENCE_THRESHOLD,
            nms_thresh=config.NMS_THRESHOLD
        )

        # ウォームアップ（最初の推論を高速化）
        inference_engine.warmup(num_iterations=3)

        logger.info("Inference Engine ready!")

    except Exception as e:
        logger.error(f"Failed to initialize inference engine: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    # logsディレクトリ作成
    os.makedirs('logs', exist_ok=True)

    # 推論エンジン初期化
    initialize_inference_engine()

    logger.info(f"Starting server on http://0.0.0.0:{config.PORT}")
    logger.info(f"Debug mode: {config.DEBUG}")
    logger.info(f"Model: {config.MODEL_TYPE} ({config.MODEL_PATH})")
    logger.info(f"Device: {config.DEVICE}")

    # サーバー起動
    socketio.run(
        app,
        host='0.0.0.0',
        port=config.PORT,
        debug=config.DEBUG,
        allow_unsafe_werkzeug=True  # 開発用
    )
