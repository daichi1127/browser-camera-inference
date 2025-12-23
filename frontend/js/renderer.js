// 検出結果描画クラス
class DetectionRenderer {
    constructor() {
        this.canvas = document.getElementById('overlayCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.colors = {};
        this.confidenceThreshold = 0.5;

        // 信頼度スライダー
        this.confidenceSlider = document.getElementById('confidenceSlider');
        this.confidenceValue = document.getElementById('confidenceValue');

        this.confidenceSlider.addEventListener('input', (e) => {
            this.confidenceThreshold = parseFloat(e.target.value);
            this.confidenceValue.textContent = this.confidenceThreshold.toFixed(2);
        });

        // Canvasリサイズ監視
        this.observeVideoResize();
    }

    observeVideoResize() {
        const videoElement = document.getElementById('videoElement');

        const resizeObserver = new ResizeObserver(() => {
            this.resizeCanvas();
        });

        resizeObserver.observe(videoElement);
    }

    resizeCanvas() {
        const videoElement = document.getElementById('videoElement');
        this.canvas.width = videoElement.clientWidth;
        this.canvas.height = videoElement.clientHeight;
    }

    drawDetections(detections) {
        // Canvasクリア
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        if (!detections || detections.length === 0) {
            return;
        }

        // ビデオの実際のサイズとCanvasサイズの比率
        const videoElement = document.getElementById('videoElement');
        const scaleX = this.canvas.width / videoElement.videoWidth;
        const scaleY = this.canvas.height / videoElement.videoHeight;

        // 検出結果を描画
        detections.forEach(detection => {
            // 信頼度フィルタ
            if (detection.confidence < this.confidenceThreshold) {
                return;
            }

            const [x1, y1, x2, y2] = detection.bbox;

            // スケール調整
            const sx1 = x1 * scaleX;
            const sy1 = y1 * scaleY;
            const sx2 = x2 * scaleX;
            const sy2 = y2 * scaleY;

            const width = sx2 - sx1;
            const height = sy2 - sy1;

            // クラスごとの色を取得
            const color = this.getColorForClass(detection.class);

            // バウンディングボックス描画
            this.ctx.strokeStyle = color;
            this.ctx.lineWidth = 3;
            this.ctx.strokeRect(sx1, sy1, width, height);

            // ラベル背景
            const label = `${detection.class} ${(detection.confidence * 100).toFixed(0)}%`;
            this.ctx.font = 'bold 16px Arial';
            const textWidth = this.ctx.measureText(label).width;
            const textHeight = 20;

            this.ctx.fillStyle = color;
            this.ctx.fillRect(sx1, sy1 - textHeight - 4, textWidth + 10, textHeight + 4);

            // ラベルテキスト
            this.ctx.fillStyle = 'white';
            this.ctx.fillText(label, sx1 + 5, sy1 - 8);
        });
    }

    getColorForClass(className) {
        // クラスごとに一貫した色を割り当て
        if (!this.colors[className]) {
            this.colors[className] = this.generateColor(className);
        }
        return this.colors[className];
    }

    generateColor(str) {
        // 文字列から一貫性のある色を生成
        let hash = 0;
        for (let i = 0; i < str.length; i++) {
            hash = str.charCodeAt(i) + ((hash << 5) - hash);
        }

        const hue = Math.abs(hash % 360);
        return `hsl(${hue}, 70%, 50%)`;
    }

    clear() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    }
}

// グローバルインスタンス
window.renderer = new DetectionRenderer();
