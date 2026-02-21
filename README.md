# 🎓 Smart Exam Proctoring System (AI-Based)

An AI-powered automated exam monitoring system that detects suspicious behavior during online examinations using Computer Vision and Deep Learning.

The system analyzes recorded exam videos to detect:

- Face absence
- Multiple persons
- Forbidden objects (mobile phone, book)

It computes a final exam integrity **risk score** and generates a detailed report with visual evidence and dashboard analytics.

---

# 🚀 Features

- 🎥 Video frame extraction
- 🙂 Face presence detection (DNN SSD)
- 👥 Person count monitoring (YOLO)
- 📱 Forbidden object detection (YOLO)
- 🧠 Behavior risk analysis engine
- 📊 Interactive dashboard
- 📄 Automatic report generation (JSON + text)
- 🖼 Evidence frame storage
- 🌐 Flask web interface
- 🛡 Robust error handling

---

# 🏗 System Workflow
 Video → Frame Extraction → Detection Modules
→ Behavior Logic → Risk Score → Report + Dashboard


---

# 📂 Project Structure

smart_exam_proctoring/
│
├── app/ # Flask web app
│ ├── templates/
│ │ ├── index.html
│ │ ├── result.html
│ │ └── dashboard.html
│ ├── static/
│ └── app.py
│
├── src/ # AI modules
│ ├── frame_extractor.py
│ ├── face_detector.py
│ ├── Person_Count_Detection.py
│ ├── object_detector.py
│ ├── behavior_logic.py
│ ├── report_generator.py
│ └── robustness.py
│
├── notebooks/ # Experiments & analysis
│ ├── 01_video_exploration.ipynb
│ ├── 02_detection_testing.ipynb
│ └── 03_behavior_analysis.ipynb
│
├── models/
├── outputs/
├── docs/ # Screenshots
│ ├── index.png
│ ├── dashboard.png
│ └── detection.png
│
├── requirements.txt
└── README.md


---

# ⚙ Installation


---

# ⚙ Installation

```bash
git clone <your-repo-url>
cd smart_exam_proctoring
pip install -r requirements.txt

# Run Web Application

cd app
python app.py

http://127.0.0.1:5000

# Open browser:

http://127.0.0.1:5000

#📸 Screenshots
Upload Interface

Dashboard

Detection Example

#📊 Detection Modules
Face Detection

DNN SSD (ResNet backbone)

Detects face presence/absence

Flags prolonged absence

Person Detection

YOLO model

Counts persons per frame

Flags multiple persons

Forbidden Object Detection

YOLO object detector

Detects mobile phone / book

Logs timestamp & confidence

#🧠 Behavior Analysis

Rule-based risk scoring:

| Event            | Weight |
| ---------------- | ------ |
| Face Missing     | 3      |
| Multiple Persons | 5      |
| Forbidden Object | 4      |

Risk Levels:

LOW

MEDIUM

HIGH

#📄 Report Output

Generated automatically:

final_exam_report.json

final_exam_report.txt

Evidence images

#🛡 Robustness

System handles:

Empty video

Corrupt video

Low light frames

Missing model files

Processing errors

#⚠ Problems Faced

Video path encoding issues (Windows paths)

OpenCV DNN model loading errors

YOLO model dependency setup

Timeline visualization bug

Flask module import conflicts

Evidence folder synchronization

JSON log structure mismatch


#💡 Future Improvements

Real-time webcam monitoring

Face identity verification

Head pose tracking

Gaze detection

Audio cheating detection

Live alert system

Cloud deployment

# 👩‍💻 Author

Sayali Moon
AI / Machine Learning / Computer Vision Project

# 📜 License
Academic / Educational Use


---

# ✅ How to Add Images (Important)

Create folder:
smart_exam_proctoring/docs/


Save:
docs/index.png
docs/dashboard.png
docs/detection.png

## 📸 Results

### Upload Interface
![Upload](images/smart_exam_proctoring_1.png)

### Exam Report
![Report](images/smart_exam_proctoring_2.png)

### Dashboard
![Dashboard](images/smart_exam_proctoring_5.png)

### Evidence Frames
![Evidence](images/smart_exam_proctoring_4.png)