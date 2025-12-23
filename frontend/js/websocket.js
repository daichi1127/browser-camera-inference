// WebSocket管理クラス
class WebSocketManager {
    constructor() {
        this.socket = null;
        this.connected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 2000;

        // UI要素
        this.connectionStatus = document.getElementById('connectionStatus');

        this.connect();
    }

    connect() {
        console.log('WebSocketサーバーに接続中...');

        this.socket = io({
            reconnection: true,
            reconnectionDelay: this.reconnectDelay,
            reconnectionAttempts: this.maxReconnectAttempts
        });

        this.setupEventListeners();
    }

    setupEventListeners() {
        this.socket.on('connect', () => {
            console.log('WebSocket接続成功');
            this.connected = true;
            this.reconnectAttempts = 0;
            this.updateConnectionStatus('接続済み', true);
        });

        this.socket.on('disconnect', () => {
            console.log('WebSocket切断');
            this.connected = false;
            this.updateConnectionStatus('切断', false);
        });

        this.socket.on('connection_status', (data) => {
            console.log('接続状態:', data);
        });

        this.socket.on('detections', (data) => {
            this.handleDetections(data);
        });

        this.socket.on('error', (data) => {
            console.error('サーバーエラー:', data);
            alert(`エラー: ${data.message}`);
        });

        this.socket.on('connect_error', (error) => {
            console.error('接続エラー:', error);
            this.reconnectAttempts++;

            if (this.reconnectAttempts >= this.maxReconnectAttempts) {
                this.updateConnectionStatus('接続失敗', false);
                alert('サーバーへの接続に失敗しました。サーバーが起動しているか確認してください。');
            }
        });
    }

    sendFrame(base64Image) {
        if (!this.connected) {
            console.warn('WebSocketが接続されていません');
            return;
        }

        this.socket.emit('frame', {
            image: base64Image,
            timestamp: Date.now()
        });
    }

    handleDetections(data) {
        const { detections, inference_time, frame_shape } = data;

        // レンダラーに検出結果を渡す
        if (window.renderer) {
            window.renderer.drawDetections(detections);
        }

        // 統計情報を更新
        this.updateStats(detections, inference_time);
    }

    updateStats(detections, inferenceTime) {
        // 検出数
        document.getElementById('detectionCount').textContent = detections.length;

        // 推論時間
        document.getElementById('inferenceTime').textContent = `${inferenceTime.toFixed(1)} ms`;

        // FPS計算（簡易版）
        if (!this.lastStatsUpdate) {
            this.lastStatsUpdate = Date.now();
            this.frameCount = 0;
        }

        this.frameCount++;
        const now = Date.now();
        const elapsed = now - this.lastStatsUpdate;

        if (elapsed >= 1000) {
            const fps = (this.frameCount / elapsed * 1000).toFixed(1);
            document.getElementById('actualFps').textContent = `${fps} fps`;

            this.lastStatsUpdate = now;
            this.frameCount = 0;
        }

        // 検出リスト更新
        this.updateDetectionList(detections);
    }

    updateDetectionList(detections) {
        const detectionItems = document.getElementById('detectionItems');

        if (detections.length === 0) {
            detectionItems.innerHTML = '<p class="no-detections">検出なし</p>';
            return;
        }

        // クラスごとにカウント
        const classCounts = {};
        detections.forEach(det => {
            const className = det.class;
            if (!classCounts[className]) {
                classCounts[className] = {
                    count: 0,
                    maxConfidence: 0
                };
            }
            classCounts[className].count++;
            classCounts[className].maxConfidence = Math.max(
                classCounts[className].maxConfidence,
                det.confidence
            );
        });

        // HTMLに変換
        detectionItems.innerHTML = Object.entries(classCounts)
            .map(([className, data]) => {
                const confidence = (data.maxConfidence * 100).toFixed(0);
                return `
                    <div class="detection-item">
                        <span class="class-name">${className}</span>
                        ${data.count > 1 ? `<span class="confidence">x${data.count}</span>` : ''}
                        <span class="confidence">${confidence}%</span>
                    </div>
                `;
            })
            .join('');
    }

    updateConnectionStatus(status, connected) {
        this.connectionStatus.textContent = status;
        this.connectionStatus.className = connected ? 'stat-value status-connected' : 'stat-value status-disconnected';
    }

    isConnected() {
        return this.connected;
    }
}

// グローバルインスタンス
window.wsManager = new WebSocketManager();
