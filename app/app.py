from flask import Flask, render_template, request, redirect, url_for
import os
import json
import shutil
import sys

# =========================================================
# PATH SETUP
# =========================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
sys.path.append(SRC_DIR)

# =========================================================
# IMPORT PROJECT MODULES
# =========================================================
from frame_extractor import extract_frames
from face_detector import run_face_detection_dnn
from Person_Count_Detection import run_person_detection
from object_detector import run_forbidden_object_detection
from behavior_logic import compute_behavior_risk
from report_generator import generate_exam_report
from robustness import validate_video, log_error, log_info

app = Flask(__name__)

# =========================================================
# FOLDERS
# =========================================================
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
FRAMES_DIR = os.path.join(BASE_DIR, "data", "extracted_frames")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "outputs")
MODEL_DIR = os.path.join(BASE_DIR, "models", "face_dnn")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# =========================================================
# CLEAN PREVIOUS RUN
# =========================================================
def clean_previous_run():
    if os.path.exists(FRAMES_DIR):
        shutil.rmtree(FRAMES_DIR)
    os.makedirs(FRAMES_DIR, exist_ok=True)

    if os.path.exists(OUTPUT_FOLDER):
        shutil.rmtree(OUTPUT_FOLDER)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    static_ev = os.path.join(app.static_folder, "evidence")
    if os.path.exists(static_ev):
        shutil.rmtree(static_ev)

# =========================================================
# COPY EVIDENCE → STATIC
# =========================================================
def copy_evidence_to_static():
    src_root = os.path.join(OUTPUT_FOLDER, "evidence")
    dst_root = os.path.join(app.static_folder, "evidence")

    if not os.path.exists(src_root):
        log_error("Evidence folder not found")
        return

    shutil.copytree(src_root, dst_root)
    log_info("Evidence copied to static")

# =========================================================
# HOME PAGE
# =========================================================
@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":
        video = request.files.get("video")

        if not video or video.filename == "":
            return redirect(request.url)

        # ---------- CLEAN OLD SESSION ----------
        clean_previous_run()

        video_path = os.path.join(UPLOAD_FOLDER, video.filename)
        video.save(video_path)

        # ---------- ROBUSTNESS: VALIDATE VIDEO ----------
        ok, msg = validate_video(video_path)
        if not ok:
            log_error(msg)
            return f"Invalid video: {msg}"

        log_info("Processing started")

        # ---------- SAFE PIPELINE ----------
        try:
            extract_frames(video_path, FRAMES_DIR, desired_fps=2)

            run_face_detection_dnn(
                FRAMES_DIR,
                MODEL_DIR,
                OUTPUT_FOLDER,
                fps=2,
                absence_threshold=5
            )

            run_person_detection(FRAMES_DIR, OUTPUT_FOLDER)
            run_forbidden_object_detection(FRAMES_DIR, OUTPUT_FOLDER)

            compute_behavior_risk(OUTPUT_FOLDER)
            generate_exam_report(OUTPUT_FOLDER)

            copy_evidence_to_static()

        except Exception as e:
            log_error(str(e))
            return f"Processing failed: {str(e)}"

        log_info("Processing finished")

        return redirect(url_for("result"))

    return render_template("index.html")

# =========================================================
# RESULT PAGE
# =========================================================
@app.route("/result")
def result():

    report_path = os.path.join(OUTPUT_FOLDER, "final_exam_report.json")

    if not os.path.exists(report_path):
        return "No report found"

    with open(report_path) as f:
        report = json.load(f)

    static_evidence_path = os.path.join(app.static_folder, "evidence")

    evidence = {}
    folders = ["face_missing", "multiple_person_frames", "forbidden_frames"]

    for folder in folders:
        folder_path = os.path.join(static_evidence_path, folder)

        if os.path.exists(folder_path):
            imgs = sorted(os.listdir(folder_path))
            evidence[folder] = [f"evidence/{folder}/{img}" for img in imgs]
        else:
            evidence[folder] = []

    return render_template("result.html", report=report, evidence=evidence)

# =========================================================
# DASHBOARD PAGE
# =========================================================
@app.route("/dashboard")
def dashboard():

    def load(path):
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
        return []

    report = load(os.path.join(OUTPUT_FOLDER, "final_exam_report.json"))
    face = load(os.path.join(OUTPUT_FOLDER, "face_suspicious_events.json"))
    person = load(os.path.join(OUTPUT_FOLDER, "person_violations.json"))
    forbidden = load(os.path.join(OUTPUT_FOLDER, "forbidden_objects.json"))

    stats = {
        "risk_level": report.get("risk_level", "UNKNOWN"),
        "risk_score": report.get("risk_score", 0),
        "total_events": report.get("total_events", 0),
        "face_events": len(face),
        "person_events": len(person),
        "forbidden_events": len(forbidden),
        "max_persons": max([p.get("persons", 0) for p in person], default=0)
    }

    # object frequency
    obj_counts = {}
    for ev in forbidden:
        obj = ev.get("object", "unknown")
        obj_counts[obj] = obj_counts.get(obj, 0) + 1

    obj_labels = list(obj_counts.keys())
    obj_values = list(obj_counts.values())

    # timeline
    timeline = []
    for ev in face:
        timeline.append(ev.get("start_time", 0))
    for ev in person:
        timeline.append(ev.get("timestamp", 0))
    for ev in forbidden:
        timeline.append(ev.get("timestamp", 0))

    timeline = sorted(timeline)

    # thumbnails
    thumbs = []
    evidence_root = os.path.join(app.static_folder, "evidence")
    for folder in ["face_missing", "multiple_person_frames", "forbidden_frames"]:
        path = os.path.join(evidence_root, folder)
        if os.path.exists(path):
            imgs = sorted(os.listdir(path))[:6]
            for img in imgs:
                thumbs.append(f"evidence/{folder}/{img}")

    return render_template(
        "dashboard.html",
        stats=stats,
        obj_labels=obj_labels,
        obj_values=obj_values,
        timeline=timeline,
        thumbs=thumbs
    )

# =========================================================
# RUN
# =========================================================
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)