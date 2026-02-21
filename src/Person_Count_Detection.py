from ultralytics import YOLO
import os
import json
import cv2


def draw_label(frame, text, x1, y1, color):
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.6
    thickness = 2

    (w, h), _ = cv2.getTextSize(text, font, scale, thickness)

    if y1 - h - 5 < 0:
        y_text = y1 + h + 5
    else:
        y_text = y1 - 5

    cv2.putText(frame, text, (x1, y_text), font, scale, color, thickness)


def run_person_detection(
    frames_folder,
    output_folder,
    fps=2,
    violation_threshold=1
):

    # ==============================
    # EVIDENCE FOLDER (FIXED)
    # ==============================
    evidence_root = os.path.join(output_folder, "evidence")
    vis_folder = os.path.join(evidence_root, "multiple_person_frames")

    os.makedirs(vis_folder, exist_ok=True)

    # ==============================
    # LOAD YOLO
    # ==============================
    model = YOLO("yolov8n.pt")

    frame_files = sorted([
        f for f in os.listdir(frames_folder)
        if f.endswith(".jpg")
    ])

    frame_duration = 1 / fps

    person_log = []
    violations = []

    for idx, frame_file in enumerate(frame_files):

        frame_path = os.path.join(frames_folder, frame_file)
        frame = cv2.imread(frame_path)
        timestamp = round(idx * frame_duration, 2)

        results = model(frame_path)

        person_count = 0

        for r in results:
            for box in r.boxes:

                cls_id = int(box.cls[0])
                label = model.names[cls_id]
                conf = float(box.conf[0])

                if label == "person":
                    person_count += 1

                    x1, y1, x2, y2 = map(int, box.xyxy[0])

                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                    draw_label(
                        frame,
                        f"PERSON {conf:.2f}",
                        x1,
                        y1,
                        (0, 255, 0)
                    )

        person_log.append({
            "frame": frame_file,
            "timestamp": timestamp,
            "persons": person_count
        })

        # ==============================
        # VIOLATION CHECK
        # ==============================
        if person_count > violation_threshold:

            violations.append({
                "event": "Multiple Persons",
                "frame": frame_file,
                "timestamp": timestamp,
                "persons": person_count,
                "severity": "Critical"
            })

            # SAVE EVIDENCE FRAME
            save_path = os.path.join(vis_folder, frame_file)
            cv2.imwrite(save_path, frame)

    # ==============================
    # SAVE LOGS
    # ==============================
    with open(os.path.join(output_folder, "person_count_log.json"), "w") as f:
        json.dump(person_log, f, indent=4)

    with open(os.path.join(output_folder, "person_violations.json"), "w") as f:
        json.dump(violations, f, indent=4)

    print("✅ Person detection completed")
    print(f"⚠ Violations: {len(violations)}")
    print(f"📂 Multiple-person frames saved in: {vis_folder}")


if __name__ == "__main__":

    frames_folder = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\data\extracted_frames"
    output_folder = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\outputs\reports"

    run_person_detection(
        frames_folder,
        output_folder,
        fps=2,
        violation_threshold=1
    )
