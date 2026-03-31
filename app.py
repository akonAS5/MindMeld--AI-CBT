import os
import logging
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from sqlalchemy import func  # Moved to top for consistency
from genai_client import get_gemini_reply

# --- 1. Setup & Configuration ---
app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-123')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mindmend.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Database and Login Initialization
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# --- 2. Database Models ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    interactions = db.relationship('Interaction', backref='owner', lazy=True)

class Interaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    emotion = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- 3. Authentication Routes ---

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username").strip()
        password = request.form.get("password")
        
        if User.query.filter_by(username=username).first():
            flash("Username already taken!", "error")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username").strip()
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()

        if not user:
            flash("You are not registered. Please create an account first.", "error")
            return redirect(url_for('register'))

        if check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('profile'))
        else:
            flash("Incorrect password. Please try again.", "error")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- 4. Dashboard API Routes ---

@app.route("/get_profile_data")
@login_required
def get_profile_data():
    # Pulls emotion counts for the frontend chart
    stats = db.session.query(
        Interaction.emotion, func.count(Interaction.id)
    ).filter_by(user_id=current_user.id).group_by(Interaction.emotion).all()
    
    chart_data = {emotion: count for emotion, count in stats}
    return jsonify(chart_data)

@app.route("/generate_wellness_report")
@login_required
def generate_report():
    # Fetches recent emotions to generate AI feedback
    recent = Interaction.query.filter_by(user_id=current_user.id)\
             .order_by(Interaction.timestamp.desc()).limit(10).all()
    
    emotions_list = [i.emotion for i in recent]
    
    if not emotions_list:
        return jsonify({"report": "No data yet. Start a chat to see insights!"})

    prompt = f"The user has recently felt: {', '.join(emotions_list)}. Provide a 2-sentence supportive wellness insight for {current_user.username}."
    report = get_gemini_reply(prompt)
    return jsonify({"report": report})

# --- 5. Main Page Routes ---

@app.route("/")
@login_required
def profile():
    """Calculates user statistics for the dashboard."""
    last_week = datetime.utcnow() - timedelta(days=7)
    weekly_chats = Interaction.query.filter(
        Interaction.user_id == current_user.id,
        Interaction.timestamp >= last_week
    ).count()

    emotion_weights = {
        'happy': 100, 'surprised': 80, 'neutral': 60, 
        'sad': 40, 'fearful': 30, 'disgusted': 20, 'angry': 10
    }
    
    all_interactions = Interaction.query.filter_by(user_id=current_user.id).all()
    if all_interactions:
        total_score = sum(emotion_weights.get(i.emotion, 60) for i in all_interactions)
        health_rate = round(total_score / len(all_interactions))
    else:
        health_rate = 0

    return render_template("profile.html", 
                           user=current_user, 
                           weekly_chats=weekly_chats, 
                           health_rate=health_rate)

@app.route("/chat_room")
@login_required 
def home():
    return render_template("index.html", user=current_user)

@app.route("/chat", methods=["POST"])
@login_required
def chat():
    try:
        data = request.get_json() or {}
        user_msg = data.get("message", "").strip()
        user_emotion = data.get("emotion", "neutral")

        # Saves the interaction to the database for tracking
        new_stat = Interaction(user_id=current_user.id, emotion=user_emotion)
        db.session.add(new_stat)
        db.session.commit()

        if not user_msg:
            return jsonify({"reply": "⚠️ Please enter a message."}), 400

        context_prompt = f"[User {current_user.username} looks {user_emotion}] {user_msg}"
        reply = get_gemini_reply(context_prompt, model=data.get("model"), temperature=data.get("temperature"))
        
        return jsonify({"reply": reply, "detected_emotion": user_emotion})
    except Exception as e:
        logger.error(f"Error in /chat: {str(e)}")
        return jsonify({"reply": "⚠️ Error processing request."}), 500

if __name__ == "__main__":
    # Ensure DB tables are created
    with app.app_context():
        db.create_all() 
    
    # Use the PORT env var provided by Render, default to 5000
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)