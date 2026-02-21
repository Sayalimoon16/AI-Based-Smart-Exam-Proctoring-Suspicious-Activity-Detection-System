import cv2
import os
from datetime import datetime


LOG_FILE = os.path.join("outputs", "reports", "system_log.txt")


def log_info(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.now()}] INFO: {msg}\n")


def log_error(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.now()}] ERROR: {msg}\n")


# ---------- VIDEO VALIDATION ----------
def validate_video(video_path):

    if not os.path.exists(video_path):
        return False, "Video file not found"

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return False, "Cannot open video (corrupt or unsupported)"

    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()

    if frame_count == 0:
        return False, "Video has zero frames"

    return True, "OK"


# ---------- LIGHT CHECK ----------
def is_low_light(frame, threshold=40):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return gray.mean() < threshold


# ---------- RESOLUTION CHECK ----------
def is_low_resolution(frame, min_w=320, min_h=240):
    h, w = frame.shape[:2]
    return w < min_w or h < min_h


# ---------- MODEL CHECK ----------
def check_model_files(*paths):
    for p in paths:
        if not os.path.exists(p):
            raise FileNotFoundError(f"Model file missing: {p}")


if __name__ == "__main__":

    test_video = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\data\raw_videos\exam_text.mp4"   # change path if needed

    ok, msg = validate_video(test_video)

    if ok:
        print("✅ Video valid")
    else:
        print("❌ Video invalid:", msg)