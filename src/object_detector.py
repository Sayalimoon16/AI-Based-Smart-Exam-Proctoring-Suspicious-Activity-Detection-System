import cv2
from ultralytics import YOLO
import os
import json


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


def run_forbidden_object_detection(
    frames_folder,
    output_folder,
    fps=2
):

    # ==============================
    # EVIDENCE FOLDER (FIXED)
    # ==============================
    evidence_root = os.path.join(output_folder, "evidence")
    vis_folder = os.path.join(evidence_root, "forbidden_frames")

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
    detection_log = []

    forbidden_classes = ["cell phone", "book"]

    for idx, frame_file in enumerate(frame_files):

        frame_path = os.path.join(frames_folder, frame_file)
        frame = cv2.imread(frame_path)
        timestamp = round(idx * frame_duration, 2)

        results = model(frame_path)

        found_forbidden = False

        for r in results:
            for box in r.boxes:

                cls_id = int(box.cls[0])
                label = model.names[cls_id]
                conf = float(box.conf[0])

                if label in forbidden_classes:

                    found_forbidden = True

                    x1, y1, x2, y2 = map(int, box.xyxy[0])

                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)

                    draw_label(
                        frame,
                        f"{label.upper()} {conf:.2f}",
                        x1,
                        y1,
                        (0, 0, 255)
                    )

                    detection_log.append({
                        "frame": frame_file,
                        "timestamp": timestamp,
                        "object": label,
                        "confidence": round(conf, 3),
                        "severity": "High"
                    })

        # ==============================
        # SAVE EVIDENCE FRAME
        # ==============================
        if found_forbidden:
            save_path = os.path.join(vis_folder, frame_file)
            cv2.imwrite(save_path, frame)

    # ==============================
    # SAVE LOG
    # ==============================
    json_path = os.path.join(output_folder, "forbidden_objects.json")
    with open(json_path, "w") as f:
        json.dump(detection_log, f, indent=4)

    print("✅ Forbidden object detection completed")
    print(f"⚠ Forbidden detections: {len(detection_log)}")
    print(f"📂 Forbidden frames saved in: {vis_folder}")


if __name__ == "__main__":

    frames_folder = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\data\extracted_frames"
    output_folder = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\outputs\reports"

    run_forbidden_object_detection(
        frames_folder,
        output_folder,
        fps=2
    )
