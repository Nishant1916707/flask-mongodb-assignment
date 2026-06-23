import os
import json
from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME   = os.getenv("DB_NAME", "tutedude_db")

def get_db():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        return client[DB_NAME]
    except (ConnectionFailure, ServerSelectionTimeoutError):
        return None

@app.route("/api", methods=["GET"])
def api():
    try:
        with open("data.json", "r") as f:
            data = json.load(f)
        return jsonify({"status": "success", "count": len(data), "data": data}), 200
    except FileNotFoundError:
        return jsonify({"status": "error", "message": "data.json not found"}), 404

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/submit", methods=["POST"])
def submit():
    try:
        name   = request.form.get("name", "").strip()
        email  = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()

        if not name or not email or not course:
            return render_template("index.html", error="All fields are required.")

        db = get_db()
        if db is None:
            return render_template("index.html", error="Database connection failed. Check MONGO_URI in .env")

        student = {
            "name": name,
            "email": email,
            "course": course,
            "submitted_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        }
        result = db.students.insert_one(student)

        if result.inserted_id:
            return redirect(url_for("success"))
        else:
            return render_template("index.html", error="Failed to insert data.")

    except Exception as e:
        return render_template("index.html", error=f"Error: {str(e)}")

@app.route("/success")
def success():
    return render_template("success.html")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
