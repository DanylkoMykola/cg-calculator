# UAV CG Calculator

A Streamlit-based web application to calculate the Aerodynamic Center (AC) and recommended Center of Gravity (CG) for a multi-panel (3-panel) fixed-wing UAV.

## Features
- **3-Panel Geometry:** Define Root, Mid, and Tip panels with individual chords, spans, and sweep angles.
- **Aerodynamic Calculations:** Automatically calculates Total Wing Area, Mean Aerodynamic Chord (MAC), and the global Aerodynamic Center (AC).
- **CG Recommendation:** Suggests a CG position based on a user-adjustable Static Margin.
- **Visual Feedback:** Real-time top-down visualization of the wing geometry and reference points.

## Installation

### 1. Clone the repository (or copy the files)
Ensure you have `app.py` and `requirements.txt` in your project folder.

### 2. Create a Virtual Environment (Recommended)
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## Running the Application

To start the web server, run:
```bash
streamlit run app.py
```

The application will open in your default web browser (usually at `http://localhost:8501`).

## How it Works
- **X-axis:** Longitudinal axis (0 is the leading edge of the wing root).
- **Y-axis:** Spanwise axis.
- **AC Calculation:** The Aerodynamic Center is calculated at 25% of the Mean Aerodynamic Chord (MAC) for each panel and then area-weighted for the total wing.
- **Static Margin:** The recommended CG is positioned forward of the AC by a percentage of the MAC (Static Margin).
