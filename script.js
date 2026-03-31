// script.js
import { EmotionEngine } from './emotionEngine.js';

// 1. Initialize the Separate Vision Module
// We pass the IDs of the video and label elements defined in index.html
const vision = new EmotionEngine("userVideo", "emotionLabel");
vision.init();

// 2. DOM Element Selectors
const chatWindow = document.getElementById("chatWindow");
const chatInput = document.getElementById("chatInput");
const langSelect = document.getElementById("langSelect");
const ttsToggle = document.getElementById("ttsToggle");
const sendButton = document.getElementById("sendButton");
const micButton = document.getElementById("micButton");

// 3. Constant Speech Parameters
const CONST_RATE = 1.0;
const CONST_PITCH = 1.0;

let ttsEnabled = true;
let isSending = false;

// --- 4. Language & TTS Logic ---

// Restore Mute/Unmute Toggle
ttsToggle.onclick = () => {
    ttsEnabled = !ttsEnabled;
    ttsToggle.textContent = ttsEnabled ? "🔊" : "🔇";
};

/**
 * Handles Text-to-Speech with hardcoded rate/pitch 
 * and dynamic language selection.
 */
function speakText(text) {
    if (!ttsEnabled || !window.speechSynthesis) return;
    
    // Stop any ongoing speech to prevent overlapping
    window.speechSynthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    
    // Dynamically pull the language currently selected in the dropdown
    utterance.lang = langSelect.value;
    utterance.rate = CONST_RATE;
    utterance.pitch = CONST_PITCH;
    
    window.speechSynthesis.speak(utterance);
}

// --- 5. Chat Interface Logic ---

/**
 * Appends messages to the UI with Robot and Human avatars.
 */
function appendMessage(sender, text) {
    const row = document.createElement("div");
    row.className = `msg ${sender === "You" ? "user-message" : "bot-message"}`;
    
    // Icons: 🧑 for Human, 🤖 for Robot
    const avatarIcon = sender === "You" ? "🧑" : "🤖";
    const avatarClass = sender === "You" ? "user" : "bot";

    row.innerHTML = `
        <div class="avatar ${avatarClass}">${avatarIcon}</div>
        <div class="bubble-container" style="display: flex; flex-direction: column; gap: 4px;">
            <div class="bubble">${text}</div>
            <button class="copy-btn" style="align-self: flex-start; font-size: 10px; background: transparent; border: 1px solid rgba(255,255,255,0.1); color: var(--muted); cursor: pointer; padding: 2px 6px; border-radius: 4px;">Copy</button>
        </div>
    `;
    
    // Copy functionality for each bubble
    row.querySelector(".copy-btn").onclick = () => {
        navigator.clipboard.writeText(text);
        const btn = row.querySelector(".copy-btn");
        btn.textContent = "Copied!";
        setTimeout(() => btn.textContent = "Copy", 1000);
    };

    chatWindow.appendChild(row);
    chatWindow.scrollTop = chatWindow.scrollHeight;

    // Trigger AI Voice if bot sends the message
    if (sender === "Bot") speakText(text);
}

/**
 * Captures input and sends it to the Flask backend with emotion data.
 */
async function sendMessage() {
    const text = chatInput.value.trim();
    if (!text || isSending) return;

    isSending = true;
    sendButton.disabled = true;
    
    appendMessage("You", text);
    chatInput.value = "";

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ 
                message: text, 
                emotion: vision.getEmotion() // Pulling current mood from the Module
            }),
        });
        
        const data = await response.json();
        const reply = data.reply || "🤖 I'm having trouble thinking right now.";
        appendMessage("Bot", reply);

    } catch (err) {
        console.error("Chat Error:", err);
        appendMessage("Bot", "⚠️ Connection to MINDméld server failed.");
    } finally {
        isSending = false;
        sendButton.disabled = false;
        chatInput.focus();
    }
}

// --- 6. Speech Recognition (STT / Voice Typing) ---

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;

    micButton.onclick = () => {
        // Crucial: Update the recognition language to the dropdown value before starting
        recognition.lang = langSelect.value;
        recognition.start();
        micButton.textContent = "🎙️...";
        micButton.style.boxShadow = "0 0 15px var(--accent2)";
    };

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        chatInput.value = transcript;
        sendMessage(); // Automatically send after voice capture
    };

    recognition.onend = () => {
        micButton.textContent = "🎤";
        micButton.style.boxShadow = "none";
    };

    recognition.onerror = (event) => {
        console.error("Speech Recognition Error:", event.error);
        micButton.textContent = "🎤";
    };
} else {
    micButton.style.display = "none";
}

// --- 7. Event Listeners ---

sendButton.onclick = sendMessage;

chatInput.onkeydown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
};

// Log successful initialization
console.log("MINDméld Core Logic Initialized. Mode: Modular Vision + Integrated Voice.");