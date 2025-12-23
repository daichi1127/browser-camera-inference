// カメラ管理クラス
class CameraManager {
    constructor() {
        this.videoElement = document.getElementById('videoElement');
        this.canvas = document.createElement('canvas');
        this.ctx = this.canvas.getContext('2d');
        this.stream = null;
        this.isStreaming = false;
        this.targetFps = 10;
        this.lastFrameTime = 0;
        this.frameInterval = 1000 / this.targetFps;
        this.animationFrameId = null;

        // UI要素
        this.startBtn = document.getElementById('startBtn');
        this.stopBtn = document.getElementById('stopBtn');
        this.cameraSelect = document.getElementById('cameraSelect');
        this.fpsSlider = document.getElementById('fpsSlider');
        this.fpsValue = document.getElementById('fpsValue');

        this.initEventListeners();
        this.enumerateCameras();
    }

    initEventListeners() {
        this.startBtn.addEventListener('click', () => this.start());
        this.stopBtn.addEventListener('click', () => this.stop());

        this.fpsSlider.addEventListener('input', (e) => {
            this.targetFps = parseInt(e.target.value);
            this.fpsValue.textContent = this.targetFps;
            this.frameInterval = 1000 / this.targetFps;
        });
    }

    async enumerateCameras() {
        try {
            const devices = await navigator.mediaDevices.enumerateDevices();
            const videoDevices = devices.filter(device => device.kind === 'videoinput');

            this.cameraSelect.innerHTML = '';

            if (videoDevices.length === 0) {
                this.cameraSelect.innerHTML = '<option>カメラが見つかりません</option>';
                return;
            }

            videoDevices.forEach((device, index) => {
                const option = document.createElement('option');
                option.value = device.deviceId;
                option.text = device.label || `カメラ ${index + 1}`;
                this.cameraSelect.appendChild(option);
            });

        } catch (error) {
            console.error('カメラの列挙エラー:', error);
        }
    }

    async start() {
        try {
            const deviceId = this.cameraSelect.value;

            const constraints = {
                video: {
                    deviceId: deviceId ? { exact: deviceId } : undefined,
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                },
                audio: false
            };

            this.stream = await navigator.mediaDevices.getUserMedia(constraints);
            this.videoElement.srcObject = this.stream;

            // ビデオメタデータ読み込み完了を待つ
            await new Promise((resolve) => {
                this.videoElement.onloadedmetadata = () => {
                    this.videoElement.play();
                    resolve();
                };
            });

            // Canvasサイズをビデオに合わせる
            this.canvas.width = this.videoElement.videoWidth;
            this.canvas.height = this.videoElement.videoHeight;

            this.isStreaming = true;
            this.startBtn.disabled = true;
            this.stopBtn.disabled = false;
            this.cameraSelect.disabled = true;

            // フレーム送信開始
            this.captureLoop();

            console.log('カメラ開始:', this.canvas.width, 'x', this.canvas.height);

        } catch (error) {
            console.error('カメラアクセスエラー:', error);
            alert('カメラへのアクセスに失敗しました。ブラウザの設定を確認してください。');
        }
    }

    stop() {
        this.isStreaming = false;

        if (this.animationFrameId) {
            cancelAnimationFrame(this.animationFrameId);
            this.animationFrameId = null;
        }

        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }

        this.videoElement.srcObject = null;

        this.startBtn.disabled = false;
        this.stopBtn.disabled = true;
        this.cameraSelect.disabled = false;

        console.log('カメラ停止');
    }

    captureLoop() {
        if (!this.isStreaming) return;

        const now = Date.now();
        const elapsed = now - this.lastFrameTime;

        if (elapsed >= this.frameInterval) {
            this.lastFrameTime = now;
            this.captureFrame();
        }

        this.animationFrameId = requestAnimationFrame(() => this.captureLoop());
    }

    captureFrame() {
        // ビデオフレームをCanvasに描画
        this.ctx.drawImage(this.videoElement, 0, 0, this.canvas.width, this.canvas.height);

        // Base64エンコード (JPEG, 品質75%)
        const base64Image = this.canvas.toDataURL('image/jpeg', 0.75);

        // WebSocketで送信
        if (window.wsManager && window.wsManager.isConnected()) {
            window.wsManager.sendFrame(base64Image);
        }
    }

    getVideoElement() {
        return this.videoElement;
    }

    getVideoDimensions() {
        return {
            width: this.canvas.width,
            height: this.canvas.height
        };
    }
}

// グローバルインスタンス
window.cameraManager = new CameraManager();
