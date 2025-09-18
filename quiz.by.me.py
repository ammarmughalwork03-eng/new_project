import os
import sys
import subprocess
from flask import Flask, render_template, request, redirect, url_for, session
import random

# ---------------- Install Flask if not installed ----------------
try:
    import flask
except ImportError:
    print("Flask not found. Installing Flask...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "flask"])
    import flask

# ---------------- Create folder structure ----------------
if not os.path.exists("templates"):
    os.makedirs("templates")
if not os.path.exists("static"):
    os.makedirs("static")

# ---------------- Write quiz.html ----------------
quiz_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>🎉 Fun Interactive Quiz 🎉</title>
    <link href="https://fonts.googleapis.com/css2?family=Luckiest+Guy&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Luckiest Guy', cursive;
            background: linear-gradient(135deg, #ff9a9e 0%, #fad0c4 100%);
            color: #333;
            text-align: center;
            padding: 50px;
        }
        h1 {
            font-size: 48px;
            margin-bottom: 20px;
            text-shadow: 2px 2px #fff;
        }
        .question { font-size: 24px; margin: 20px 0; }
        .options button {
            display: block;
            font-size: 18px;
            margin: 10px auto;
            padding: 12px 25px;
            width: 300px;
            border: 2px solid #fff;
            border-radius: 15px;
            background-color: #ffecd2;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .options button:hover {
            background-color: #ffadad;
            transform: scale(1.05);
        }
        .progress { margin: 15px 0; font-size: 18px; }
    </style>
</head>
<body>
    <h1>🧠 Fun Interactive Quiz</h1>
    <div class="progress">Question {{ q_number }} / {{ total }} | Score: {{ score }}</div>
    <div class="question">{{ question }}</div>
    <form method="POST" id="quizForm">
        <div class="options">
            {% for opt in options %}
            <button type="submit" name="answer" value="{{ opt }}" onclick="playSound('{{ opt }}')">{{ opt }}</button>
            {% endfor %}
        </div>
    </form>

    <!-- Audio elements -->
    <audio id="correctSound" src="{{ url_for('static', filename='correct.mp3') }}"></audio>
    <audio id="wrongSound" src="{{ url_for('static', filename='wrong.mp3') }}"></audio>

    <script>
        const answer = "{{ correct_answer }}";
        function playSound(selected) {
            selected = selected.toLowerCase();
            let correctAnswer = answer.toLowerCase();
            if (selected === correctAnswer) {
                document.getElementById('correctSound').play();
            } else {
                document.getElementById('wrongSound').play();
            }
        }
    </script>
</body>
</html>'''

with open("templates/quiz.html", "w", encoding="utf-8") as f:
    f.write(quiz_html)

# ---------------- Write result.html ----------------
result_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Quiz Result</title>
    <link href="https://fonts.googleapis.com/css2?family=Luckiest+Guy&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Luckiest Guy', cursive; background: #ffecd2; text-align: center; padding: 50px; }
        .result { font-size: 36px; margin: 20px; color: #ff6f61; }
        .msg { font-size: 24px; margin-top: 20px; color: #333; }
        a { display: inline-block; margin-top: 30px; font-size: 22px; text-decoration: none; color: #ff6f61; border: 2px solid #ff6f61; padding: 10px 20px; border-radius: 10px; transition: all 0.3s ease; }
        a:hover { background-color: #ff6f61; color: #fff; }
    </style>
</head>
<body>
    <h1>🏁 Quiz Completed!</h1>
    <div class="result">Your Score: {{ score }} / {{ total }}</div>
    <div class="msg">{{ msg }}</div>
    <a href="{{ url_for('quiz') }}">Play Again 🔄</a>
</body>
</html>'''

with open("templates/result.html", "w", encoding="utf-8") as f:
    f.write(result_html)

# ---------------- Flask App ----------------
app = Flask(__name__)
app.secret_key = "supersecretkey"

quiz_data = [
    {"q": "What is 2 + 2?", "options": ["3", "4", "5", "6"], "answer": "4"},
    {"q": "What is the capital of Pakistan?", "options": ["Karachi", "Lahore", "Islamabad", "Peshawar"], "answer": "Islamabad"},
    {"q": "Which programming language is known as the language of the web?", "options": ["Python", "C++", "Java", "JavaScript"], "answer": "JavaScript"},
    {"q": "What is the capital of India?", "options": ["Mumbai", "New Delhi", "Kolkata", "Chennai"], "answer": "New Delhi"},
    {"q": "What is the capital of China?", "options": ["Beijing", "Shanghai", "Hong Kong", "Guangzhou"], "answer": "Beijing"},
    {"q": "Which planet is known as the Red Planet?", "options": ["Earth", "Mars", "Jupiter", "Venus"], "answer": "Mars"},
    {"q": "What is H2O commonly known as?", "options": ["Salt", "Water", "Oxygen", "Hydrogen"], "answer": "Water"},
    {"q": "Who wrote 'Romeo and Juliet'?", "options": ["Shakespeare", "Tolstoy", "Hemingway", "Poe"], "answer": "Shakespeare"},
    {"q": "Which animal is known as the King of the Jungle?", "options": ["Tiger", "Elephant", "Lion", "Leopard"], "answer": "Lion"},
    {"q": "Which gas do humans breathe in to survive?", "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"], "answer": "Oxygen"},
]

random.shuffle(quiz_data)

@app.route("/", methods=["GET", "POST"])
def quiz():
    if "current_q" not in session:
        session["current_q"] = 0
        session["score"] = 0

    current_q = session["current_q"]
    score = session["score"]

    if request.method == "POST":
        user_answer = request.form.get("answer", "")
        if user_answer.lower() == quiz_data[current_q]["answer"].lower():
            session["score"] += 1
        session["current_q"] += 1
        current_q = session["current_q"]
        if current_q >= len(quiz_data):
            return redirect(url_for("result"))

    return render_template("quiz.html",
                           question=quiz_data[current_q]["q"],
                           options=quiz_data[current_q]["options"],
                           correct_answer=quiz_data[current_q]["answer"],
                           q_number=current_q + 1,
                           total=len(quiz_data),
                           score=session["score"])

@app.route("/result")
def result():
    score = session.get("score", 0)
    total = len(quiz_data)
    if score == total:
        msg = "🏆 Amazing! Perfect Score!"
    elif score >= total / 2:
        msg = "🎉 Great! Above average!"
    else:
        msg = "📚 Keep practicing! You can do it!"
    session.clear()
    return render_template("result.html", score=score, total=total, msg=msg)

if __name__ == "__main__":
    print("Starting the Interactive Quiz on http://127.0.0.1:5000")
    app.run(debug=True)





