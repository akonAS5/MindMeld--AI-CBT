// emotionEngine.js
export class EmotionEngine {
    constructor(videoElementId, labelElementId) {
        this.videoEl = document.getElementById(videoElementId);
        this.labelEl = document.getElementById(labelElementId);
        this.currentEmotion = "neutral";
        this.emotionEmojiMap = {
            neutral: "NEUTRAL 😐",
            happy: "HAPPY 😊",
            sad: "SAD 🥺",
            angry: "ANGRY 😠",
            fearful: "FEARFUL 😨",
            disgusted: "DISGUSTED 🤢",
            surprised: "SURPRISED 😲"
        };
    }

    async init() {
        const MODEL_URL = "https://raw.githubusercontent.com/justadudewhohacks/face-api.js/master/weights";
        try {
            // Load necessary models
            await Promise.all([
                faceapi.nets.tinyFaceDetector.loadFromUri(MODEL_URL),
                faceapi.nets.faceExpressionNet.loadFromUri(MODEL_URL)
            ]);

            // Request Camera Access
            const stream = await navigator.mediaDevices.getUserMedia({ video: {} });
            this.videoEl.srcObject = stream;

            this.videoEl.onplay = () => {
                setInterval(async () => {
                    const detections = await faceapi
                        .detectAllFaces(this.videoEl, new faceapi.TinyFaceDetectorOptions())
                        .withFaceExpressions();

                    if (detections.length > 0) {
                        const expressions = detections[0].expressions;
                        this.currentEmotion = Object.keys(expressions).reduce((a, b) => 
                            expressions[a] > expressions[b] ? a : b
                        );
                        
                        // Update the UI Label with text + emoji
                        if (this.labelEl) {
                            this.labelEl.textContent = this.emotionEmojiMap[this.currentEmotion] || this.currentEmotion.toUpperCase();
                        }
                    }
                }, 600); // Efficient polling rate
            };
        } catch (e) {
            console.error("Vision Module Error:", e);
            if (this.labelEl) this.labelEl.textContent = "OFF ❌";
        }
    }

    getEmotion() {
        return this.currentEmotion;
    }
}