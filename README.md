# ShiftShield 🚀
### Smarter Industrial Shift Handovers & Machine-Risk Intelligence

**ShiftShield** is an AI-assisted industrial shift-handover and machine-risk intelligence web application designed to help industrial operators record machine observations, identify recurring warning patterns, and prioritise potential machine risks.

In industrial environments, important machine observations can sometimes be missed during shift changes. ShiftShield aims to make this process more organised by providing a centralised platform where operators can submit machine reports and access risk-related information.

## 🎯 Problem Statement

Industrial operators work in multiple shifts, and important machine-related information may not always be communicated effectively between shifts.

This can lead to:
- Missed machine warning signs.
- Repeated issues going unnoticed.
- Incomplete shift-handover information.
- Delays in identifying reports that need attention.

## 💡 Our Solution

ShiftShield provides a simple web-based platform that helps operators:

- Submit machine observations using machine IDs.
- Analyse submitted reports using predefined warning keywords.
- Identify recurring warning patterns.
- Classify reports into risk levels.
- View recommended follow-up actions.
- Maintain organised machine reports for shift handovers.

## ✨ Key Features

- **Machine Report Submission:** Enter machine IDs and machine observations.
- **Warning Pattern Detection:** Identify predefined machine warning keywords.
- **Risk Classification:** Assign risk levels using heuristic scoring rules.
- **Recurring Pattern Identification:** Highlight repeated warning patterns.
- **Safety Recommendations:** Display suggested follow-up actions for serious reports.
- **Shift Handover Support:** Help incoming operators understand previously recorded observations.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Frontend interactions |

## ⚙️ How It Works

1. An operator enters a machine ID and describes the machine observation.
2. The Flask backend receives the submitted report.
3. The system analyses the report using predefined keyword-based rules.
4. Heuristic scoring logic determines the risk category.
5. The report is stored in the SQLite database.
6. The dashboard displays the report, detected patterns, risk level, and recommended actions.

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/utkarshupase0001/ShiftShield.git
```

### 2. Open the project directory

```bash
cd ShiftShield
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

```text
http://127.0.0.1:5000
```

## 🧪 Example Test Cases

### Test Case 1 – PRESS-01

- Observation: Vibration and temperature rise.
- Result: Medium Risk.
- Detected patterns: Vibration and recurring vibration.

### Test Case 2 – MOTOR-10

- Observation: Burning smell and electrical sparking.
- Result: High Risk.
- Output: High-priority safety checklist.

*These are simulated demonstration reports used to test the prototype.*

## 🔮 Future Scope

- Integration of trained machine-learning models.
- Real-time industrial sensor data integration.
- Automatic high-priority alerts.
- Historical machine-warning trend analysis.
- Advanced predictive maintenance capabilities.
- Improved analytics and reporting.

## ⚠️ Current Limitations and Safety Disclaimer

The current prototype uses predefined keyword-based rules and heuristic risk-scoring logic. It does not yet use a trained machine-learning model.

The system is an experimental decision-support prototype, not a certified industrial safety system. Its risk classifications and recommendations are not validated predictions. Always follow official plant safety procedures and consult authorised personnel when handling machine hazards.

## 👥 Team – ShiftForge

**Project:** ShiftShield

## 📌 Project Purpose

Developed as a hackathon prototype to explore how software-based analysis can support better industrial communication, structured shift handovers, and machine-risk awareness.

---

**ShiftShield – Better Handover, Better Awareness, Smarter Industry.**
