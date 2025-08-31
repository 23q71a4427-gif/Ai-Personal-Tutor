from flask import Flask, render_template, request, redirect, url_for, flash
import requests
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = "dev-secret"

# OpenRouter API Configuration - Updated with new API key
OPENROUTER_API_KEY = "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"
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Simulated database (in-memory)
qa_history = []
feedbacks = []

def get_ai_response(question):
    """Get response from OpenRouter API"""
    try:
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:5000",  # Required by OpenRouter
            "X-Title": "AI Personal Tutor"  # Required by OpenRouter
        }
        
        payload = {
            "model": "openai/gpt-3.5-turbo",  # You can change this to other models
            "messages": [
                {"role": "system", "content": "You are a helpful and patient AI tutor. Provide clear explanations and encourage learning. Break down complex concepts into understandable parts."},
                {"role": "user", "content": question}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        response = requests.post(OPENROUTER_API_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        return data['choices'][0]['message']['content']
        
    except requests.exceptions.RequestException as e:
        print(f"OpenRouter API error: {e}")
        return "I'm having trouble connecting to my knowledge base. Please check your internet connection and try again."
    except KeyError as e:
        print(f"Error parsing API response: {e}")
        return "I received an unexpected response format. Please try again with a different question."
    except Exception as e:
        print(f"Unexpected error: {e}")
        return "An unexpected error occurred. Please try again later."

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/tutor", methods=["GET", "POST"])
def tutor():
    if request.method == "POST":
        question = request.form.get("question")
        if question:
            # Get AI response from OpenRouter
            answer = get_ai_response(question)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            qa_history.append({"question": question, "answer": answer, "timestamp": timestamp})
            return render_template("tutor.html", response=answer, history=qa_history)
    return render_template("tutor.html", history=qa_history)

@app.route("/progress")
def progress():
    return render_template("progress.html", history=qa_history)

@app.route("/history")
def history():
    return render_template("history.html", history=qa_history)

@app.route("/share")
def share():
    return render_template("share.html", history=qa_history)

@app.route("/delete")
def delete():
    return render_template("delete.html", history=qa_history)

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        message = request.form.get("message")
        if name and message:
            feedbacks.append({"name": name, "email": email, "message": message, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")})
            flash("✅ Thank you for your feedback! We'll get back to you soon.")
            return redirect(url_for("contact"))
    return render_template("contact.html")

# API endpoint to clear history
@app.route("/clear_history", methods=["POST"])
def clear_history():
    qa_history.clear()
    flash("✅ Your history has been cleared successfully.")
    return redirect(url_for("tutor"))

# API endpoint to delete account
@app.route("/delete_account", methods=["POST"])
def delete_account():
    qa_history.clear()
    feedbacks.clear()
    flash("✅ Your account and all data have been deleted successfully.")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)