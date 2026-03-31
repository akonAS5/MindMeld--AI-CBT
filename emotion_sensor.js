// Load face-api.js from CDN
const FACE_API_URL = "https://cdn.jsdelivr.net/npm/@vladmandic/face-api/dist/face-api.min.js";

export class EmotionSensor {
  constructor() {
    this.currentEmotion = "neutral";
    this.video = null;
    this.isReady = false;
  }

  async init() {
    // 1. Load the models
    const MODEL_URL = "https://raw.githubusercontent.com/justadudewhohacks/face-api.js/master/weights";
    await Promise.all([
      faceapi.nets.tinyFaceDetector.loadFromUri(MODEL_URL),
      faceapi.nets.faceExpressionNet.loadFromUri(MODEL_URL)
    ]);

    // 2. Setup Hidden Video for analysis
    this.video = document.createElement("video");
    this.video.style.display = "none";
    this.video.autoplay = true;
    this.video.muted = true;
    document.body.appendChild(this.video);

    const stream = await navigator.mediaDevices.getUserMedia({ video: {} });
    this.video.srcObject = stream;

    this.video.addEventListener("play", () => {
      this.startDetectionLoop();
    });
    this.isReady = true;
  }

  startDetectionLoop() {
    setInterval(async () => {
      const detections = await faceapi
        .detectAllFaces(this.video, new faceapi.TinyFaceDetectorOptions())
        .withFaceExpressions();

      if (detections.length > 0) {
        // Get the emotion with the highest confidence score
        const expressions = detections[0].expressions;
        this.currentEmotion = Object.keys(expressions).reduce((a, b) => 
          expressions[a] > expressions[b] ? a : b
        );
      }
    }, 1000); // Check every second
  }

  getEmotion() {
    return this.currentEmotion;
  }
}