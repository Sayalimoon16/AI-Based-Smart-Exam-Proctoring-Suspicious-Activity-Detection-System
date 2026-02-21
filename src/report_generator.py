import json
import os
from datetime import datetime


def load_json_safe(path):
    if not os.path.exists(path):
        print("⚠ Missing:", path)
        return []
    with open(path, "r") as f:
        try:
            return json.load(f)
        except Exception as e:
            print("⚠ JSON error:", path, e)
            return []


def normalize_forbidden_event(ev):
    if "objects" in ev:
        objs = ev["objects"]
        return objs if isinstance(objs, list) else [objs]

    if "object" in ev:
        return [ev["object"]]

    return ["unknown"]


def generate_exam_report(reports_folder):

    print("📂 Reports folder:", reports_folder)

    face_events = load_json_safe(os.path.join(reports_folder, "face_suspicious_events.json"))
    person_events = load_json_safe(os.path.join(reports_folder, "person_violations.json"))
    forbidden_events = load_json_safe(os.path.join(reports_folder, "forbidden_objects.json"))

    behavior_path = os.path.join(reports_folder, "behavior_summary.json")
    behavior = load_json_safe(behavior_path)

    all_events = []

    # FACE
    for ev in face_events:
        all_events.append({
            "type": "Face Missing",
            "timestamp": ev.get("start_time", ev.get("timestamp", 0)),
            "duration": ev.get("duration", 0),
            "severity": "Medium"
        })

    # PERSON
    for ev in person_events:
        all_events.append({
            "type": "Multiple Persons",
            "timestamp": ev.get("timestamp", 0),
            "persons": ev.get("persons", 0),
            "severity": "Critical"
        })

    # FORBIDDEN
    for ev in forbidden_events:
        objs = normalize_forbidden_event(ev)
        all_events.append({
            "type": "Forbidden Object",
            "timestamp": ev.get("timestamp", 0),
            "objects": objs,
            "severity": "High"
        })

    # =============================
    # RISK SUMMARY (FIXED)
    # =============================
    risk_level = "LOW"
    risk_score = 0

    if isinstance(behavior, dict) and behavior:
        risk_level = behavior.get("risk_level", "LOW")
        risk_score = behavior.get("total_score", 0)
    else:
        # fallback from events
        risk_score = len(all_events) * 5
        if risk_score > 200:
            risk_level = "HIGH"
        elif risk_score > 50:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

    report = {
        "exam_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_events": len(all_events),
        "risk_level": risk_level,
        "risk_score": risk_score,
        "events": all_events
    }

    # SAVE JSON
    json_path = os.path.join(reports_folder, "final_exam_report.json")
    with open(json_path, "w") as f:
        json.dump(report, f, indent=4)

    # SAVE TEXT
    txt_path = os.path.join(reports_folder, "final_exam_report.txt")
    with open(txt_path, "w") as f:
        f.write("SMART EXAM PROCTORING REPORT\n")
        f.write("=" * 45 + "\n\n")
        f.write(f"Exam Date: {report['exam_date']}\n")
        f.write(f"Total Suspicious Events: {report['total_events']}\n")
        f.write(f"Final Risk Score: {report['risk_score']}\n")
        f.write(f"Final Risk Level: {report['risk_level']}\n\n")

        for ev in all_events:
            if ev["type"] == "Face Missing":
                f.write(f"[Medium] Face Missing at {ev['timestamp']}s (duration {ev['duration']}s)\n")

            elif ev["type"] == "Multiple Persons":
                f.write(f"[Critical] Multiple Persons at {ev['timestamp']}s (count {ev['persons']})\n")

            elif ev["type"] == "Forbidden Object":
                objs = ", ".join(ev["objects"])
                f.write(f"[High] Forbidden Object at {ev['timestamp']}s ({objs})\n")

    print("✅ Final exam report generated")
    print("Events:", len(all_events))
    print("Risk:", risk_level, risk_score)


# =============================
# DIRECT RUN SUPPORT
# =============================
if __name__ == "__main__":

    reports_folder = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\outputs\reports"

    generate_exam_report(reports_folder)
