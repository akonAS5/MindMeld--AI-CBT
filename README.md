# MindMeld---AI-CBT-for-Teenager-s-Mental-Health
Devolved By Vaibhav Suryawanshi, Asvin Kant Sharma, Shreyas Jadhav & Pallavi Patil

A.)MindMeld – GenAI-based Conversational CBT Therapist for Teenagers 🧠💬
B.)MindMeld is an AI-powered conversational CBT (Cognitive Behavioral Therapy) assistant designed to help teenagers manage stress, anxiety, and negative thoughts.
C.)It blends Generative AI, Natural Language Processing, and emotion detection to provide a supportive, empathetic, and safe digital mental health companion.

🚀 Features:
1.) Real-time Chat 🗣 – Seamless two-way conversation with the AI therapist.
2.) Emotion Detection 🎭– Understands the emotional tone of the user’s message as well as using camera.
3.) CBT-based Guidance 🧠– Uses structured therapy techniques to help users reframe thoughts.
4.) Web Interface 🌍– Clean and user-friendly UI for easy interaction & daily use.
5.) Privacy First 🔒– No conversations are stored unless explicitly enabled & Only registerd users allowed to chat.
6.) Local & Cloud Hosting ☁️– Run locally or deploy online for remote access.

🛠 Tech Stack:
a.) Backend
  -Python (Flask, Flask-CORS)
  -Groq Meta AI/Google Gemini API for Generative AI
  -VOSK for offline voice recognition (optional)
  -Pyttsx3 for text-to-speech (optional)
  -scikit-learn / NLP models for emotion detection

b.) Frontend
   - HTML / CSS / JavaScript
   - Bootstrap / TailwindCSS (for styling)

Fetch API for backend communication

📦 Installation:
1️⃣ Clone the repository:
  bash
   Copy
   Edit
   git clone https://github.com/yourusername/mindmeld.git
 cd mindmeld

2️⃣ Set up Python virtual environment:
  bash
   Copy
   Edit
   python -m venv venv
  venv\Scripts\activate   # On Windows
  source venv/bin/activate  # On Mac/Linux

3️⃣ Install dependencies:
  bash
   Copy
   Edit
  pip install -r requirements.txt

4️⃣ Set up environment variables:
   - Create a .env file in the backend directory:
  env
   Copy
   Edit
 API_KEY=your GROQ_API_KEY_here

5️⃣ Run the backend:
  bash
   Copy
   Edit
   cd backend
 python app.py

6️⃣ Run the frontend:
   - Open index.html in your browser or use localtunnel for external access:
  bash
   Copy
   Edit
  npm install -g localtunnel
  lt --port 8000

🖼 Project Structure:

                     MindMeld
                        │
                        ├── app.py                  # Main backend app
                        ├── genai_client.py         # Client-side logic for AI interactions
                        ├── emotion_sensor.py       # Emotion detection logic
                        ├── backend / static         # Flask API & AI processing
                        │   ├── emotionEngine.js       # Trained emotion detection model
                        │   ├── requirements.txt            
                        │   └── script.js              # Styling 
                        ├── frontend / templates     # Web interface
                        │   ├── index.html             # Main chat UI& styling
                        │   ├── login.html             # User login
                        │   ├── profile.html           # User profile track-record
                        │   └── register.html         
                        ├── .env                    # API keys and secrets
                        ├── requirements.txt        # Dependencies
                        └── README.md               # Project documentation

🧪 Example Usage
User: "I feel really anxious about my exams."
MindMeld: "It sounds like you’re feeling stressed about upcoming challenges. Let’s try breaking this down into smaller, more manageable steps. What’s the first thing you can do right now to feel more in control?"



⚠ Important Notes:
-> This is not a substitute for professional therapy. MindMeld is a supportive tool, not a certified mental health provider.
-> API usage may be subject to Gemini API daily quotas (free tier = 50 requests/day).
-> Keep your .env file private to avoid exposing API keys.

📜 License:
This project is licensed under the MIT License – see the LICENSE file for details.

#💡 Future Plans:
     1.)🌐 Deployment to Vercel/Render
     2.)🎨 Premium UI redesign
     3.)🔊 Full voice conversation mode
     4.)📊 Mood tracking dashboard
     5.)📱 Mobile-friendly interface

