import json, re, socket, time
from pathlib import Path
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
STARTED = time.time()
DATA = Path(__file__).parent / "data"

def load(name):
    with open(DATA / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)

@app.context_processor
def inject_server():
    return {"hostname": socket.gethostname()}

@app.route("/")
def home():
    news = sorted(load("announcements"), key=lambda a: a["date"], reverse=True)
    courses, students = load("courses"), load("students")
    stats = {"Courses": len(courses), "Students": len(students),
             "Departments": len({s["department"] for s in students}), "Announcements": len(news)}
    return render_template("home.html", stats=stats, news=news[:2])

@app.route("/courses")
def courses():
    return render_template("courses.html", courses=load("courses"))

@app.route("/announcements")
def announcements():
    items = sorted(load("announcements"), key=lambda a: a["date"], reverse=True)
    return render_template("announcements.html", items=items)

@app.route("/students")
def students():
    return render_template("students.html", students=load("students"))

@app.route("/contact", methods=["GET", "POST"])
def contact():
    form, errors, sent = {}, {}, False
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in ("name", "email", "message")}
        if not 2 <= len(form["name"]) <= 60:
            errors["name"] = "Enter a name of 2 to 60 characters."
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", form["email"]):
            errors["email"] = "Enter a valid email address."
        if not 10 <= len(form["message"]) <= 1000:
            errors["message"] = "Enter a message of 10 to 1000 characters."
        if not errors:
            # Logged, not saved to disk, so every server instance stays stateless
            print(f"Contact message: {json.dumps(form)}", flush=True)
            form, sent = {}, True
    return render_template("contact.html", form=form, errors=errors, sent=sent), 400 if errors else 200

@app.route("/status")
def status():
    return render_template("status.html", uptime=int(time.time() - STARTED) // 60)

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

@app.route("/health")
def health():
    return jsonify(status="healthy")

@app.route("/server-info")
def server_info():
    return jsonify(hostname=socket.gethostname())

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
