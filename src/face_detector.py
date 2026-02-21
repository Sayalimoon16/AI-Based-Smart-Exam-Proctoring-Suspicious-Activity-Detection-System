import cv2
import os
import json


def run_face_detection_dnn(
    frames_folder,
    model_dir,
    output_folder,
    fps=2,
    absence_threshold=5,
    conf_threshold=0.5
):

    os.makedirs(output_folder, exist_ok=True)

    # ---------- Evidence folder (ONLY MISSING) ----------
    evidence_root = os.path.join(output_folder, "evidence")
    missing_dir = os.path.join(evidence_root, "face_missing")
    os.makedirs(missing_dir, exist_ok=True)

    # Load DNN face detector
    prototxt_path = os.path.join(model_dir, "deploy.prototxt")
    model_path = os.path.join(model_dir, "res10_300x300_ssd_iter_140000.caffemodel")

    net = cv2.dnn.readNetFromCaffe(prototxt_path, model_path)

    frame_files = sorted([
        f for f in os.listdir(frames_folder)
        if f.endswith(".jpg")
    ])

    frame_duration = 1 / fps

    current_status = None
    block_start_time = 0

    summary_log = []
    suspicious_events = []

    for idx, frame_file in enumerate(frame_files):

        frame_path = os.path.join(frames_folder, frame_file)
        frame = cv2.imread(frame_path)
        (h, w) = frame.shape[:2]

        blob = cv2.dnn.blobFromImage(
            frame,
            1.0,
            (300, 300),
            (104.0, 177.0, 123.0)
        )

        net.setInput(blob)
        detections = net.forward()

        face_found = False

        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]

            if confidence > conf_threshold:
                face_found = True
                break

        timestamp = round(idx * frame_duration, 2)
        status = "Present" if face_found else "Absent"

        # ---------- SAVE ONLY MISSING FRAME ----------
        if not face_found:
            vis_frame = frame.copy()
            cv2.putText(
                vis_frame,
                "Face Missing",
                (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )
            cv2.imwrite(os.path.join(missing_dir, frame_file), vis_frame)

        if current_status is None:
            current_status = status
            block_start_time = timestamp

        elif status != current_status:
            block_end_time = timestamp
            duration = round(block_end_time - block_start_time, 2)

            summary_log.append({
                "status": current_status,
                "start_time": block_start_time,
                "end_time": block_end_time,
                "duration": duration
            })

            if current_status == "Absent" and duration >= absence_threshold:
                suspicious_events.append({
                    "event": "Face Missing",
                    "start_time": block_start_time,
                    "end_time": block_end_time,
                    "duration": duration,
                    "severity": "Medium"
                })

            current_status = status
            block_start_time = timestamp

    # Save logs
    with open(os.path.join(output_folder, "face_presence_summary.json"), "w") as f:
        json.dump(summary_log, f, indent=4)

    with open(os.path.join(output_folder, "face_suspicious_events.json"), "w") as f:
        json.dump(suspicious_events, f, indent=4)

    print("✅ DNN Face detection completed")
    print(f"📁 Logs saved in: {output_folder}")
    print(f"⚠ Suspicious events: {len(suspicious_events)}")
    print(f"📂 Face-missing frames saved in: {missing_dir}")


if __name__ == "__main__":

    frames_folder = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\data\extracted_frames"
    model_dir = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\models\face_dnn"

    output_folder = r"C:\Users\HP\OneDrive\Desktop\smart_exam_proctoring\outputs\reports"

    run_face_detection_dnn(
        frames_folder,
        model_dir,
        output_folder,
        fps=2,
        absence_threshold=5
    )
