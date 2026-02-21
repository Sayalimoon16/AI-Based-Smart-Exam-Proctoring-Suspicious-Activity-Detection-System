import json
import os
import shutil


def load_json(path):
    """Safely load JSON file"""
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f)


def compute_behavior_risk(reports_folder):
    """Compute total suspicion score and final risk"""

    face_events = load_json(os.path.join(reports_folder, "face_suspicious_events.json"))
    person_events = load_json(os.path.join(reports_folder, "person_violations.json"))
    forbidden_events = load_json(os.path.join(reports_folder, "forbidden_objects.json"))

    total_score = 0
    breakdown = {
        "face_missing_events": len(face_events),
        "multiple_persons_events": len(person_events),
        "forbidden_frames": len(forbidden_events)
    }

    # scoring
    total_score += 2 * len(face_events)
    total_score += 5 * len(person_events)
    total_score += 3 * len(forbidden_events)

    # risk level
    if total_score <= 5:
        risk = "LOW"
    elif total_score <= 15:
        risk = "MEDIUM"
    else:
        risk = "HIGH"

    result = {
        "total_score": total_score,
        "risk_level": risk,
        "event_breakdown": breakdown
    }

    out_path = os.path.join(reports_folder, "behavior_summary.json")
    with open(out_path, "w") as f:
        json.dump(result, f, indent=4)

    print("✅ Behavior analysis completed")
    print(f"Total Score: {total_score}")
    print(f"Risk Level: {risk}")

    return face_events, person_events, forbidden_events


def save_flagged_frames(face_events, person_events, forbidden_events,
                        frames_folder, flagged_folder):
    """Copy all violation frames into flagged_frames"""

    os.makedirs(flagged_folder, exist_ok=True)

    flagged_set = set()

    # collect frames
    for ev in face_events:
        if "frame" in ev:
            flagged_set.add(ev["frame"])

    for ev in person_events:
        flagged_set.add(ev["frame"])

    for ev in forbidden_events:
        flagged_set.add(ev["frame"])

    saved = 0
    for frame in flagged_set:
        src = os.path.join(frames_folder, frame)
        dst = os.path.join(flagged_folder, frame)

        if os.path.exists(src):
            shutil.copy(src, dst)
            saved += 1

    print(f"🚩 Flagged frames saved: {saved}")


if __name__ == "__main__":

    base = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring"

    reports_folder = os.path.join(base, "outputs", "reports")
    frames_folder = os.path.join(base, "data", "extracted_frames")
    flagged_folder = os.path.join(base, "outputs", "flagged_frames")

    face_events, person_events, forbidden_events = compute_behavior_risk(reports_folder)

    save_flagged_frames(
        face_events,
        person_events,
        forbidden_events,
        frames_folder,
        flagged_folder
    )
