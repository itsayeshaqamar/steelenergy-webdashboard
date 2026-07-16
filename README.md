# ⚡ Steel Industry Energy Consumption Predictor & Analytics Dashboard

Welcome to the **Steel Industry Energy Consumption Predictor**! 🏭 This repository contains a fully interactive web application and analytical dashboard designed to monitor, visualize, and forecast electricity usage in a steel manufacturing plant. 

At its core, this project uses a trained **Random Forest Regressor** machine learning model served via **FastAPI** to predict the plant's active energy consumption (in `kWh`) based on real-time electrical, operational, and time-based metrics.

---

## 🌟 Key Features

*   **Instant Predictions:** A pre-trained `RandomForestRegressor` pipeline (`model.joblib`) is loaded into memory at startup. When you submit electrical metrics, the app returns low-latency prediction results in milliseconds.
*   **Auto-Generated Analytics:** On startup, the backend automatically reads the dataset (`steel_energy_engineered.xls`) and generates three rich Seaborn data charts if they aren't already present in your project.
*   **A Smart & Friendly UI:**
    *   **Auto-Synchronized Inputs:** The prediction form features dual-synchronized fields (e.g., matching the day select option to its corresponding name string). A lightweight JavaScript handler manages this behind the scenes so you only have to enter values once.
    *   **Pre-populated Defaults:** The form is pre-filled with normal operational values, allowing you to run your first prediction with a single click.
*   **Premium Dark Design:** Crafted with a responsive, glassmorphic layout, clean typography, hover effects, and modern CSS gradients to deliver a premium user experience.

---

## 📁 Folder Structure

Here is a quick walkthrough of the files in this project:

```text
steelenergy-webdashboard/
│-- main.py                    # FastAPI server code (contains page routes & chart generators)
│-- model.joblib               # Pre-trained Random Forest ML model pipeline
│-- requirements.txt           # Python packages needed to run this application
│-- steel_energy_engineered.xls# The plant's historical database (CSV format)
│-- DOCUMENTATION.md           # Technical documentation file
│-- README.md                  # This user-friendly guide
│-- static/                    # Generated charts served by the backend
│   ├── 1.png                  # Energy consumption by load type chart
│   ├── 2.png                  # Hourly energy consumption trends chart
│   └── 3.png                  # Correlation matrix of electrical metrics
│-- templates/                 # Jinja2 HTML page templates
│   ├── home.html              # Dashboard landing & project introduction page
│   ├── dashboard.html         # Data visualization page
│   └── predict.html           # Interactive model prediction form
```

---

## 🚀 Quick Start Guide

Follow these steps to run the application locally on your computer:

### 1. Prerequisites
Make sure you have **Python 3.9 or higher** installed.

### 2. Set Up a Virtual Environment (Recommended)
This keeps the project packages isolated from the rest of your system.

*   **On Windows (PowerShell):**
    ```powershell
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    ```
*   **On Windows (Command Prompt):**
    ```cmd
    python -m venv .venv
    .venv\Scripts\activate.bat
    ```
*   **On Linux / macOS:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

### 3. Install Dependencies
Install all the required Python libraries using `pip`:
```bash
pip install -r requirements.txt
```

### 4. Run the Server
Start the FastAPI server via Uvicorn with auto-reload enabled:
```bash
uvicorn main:app --reload
```

Open your browser and navigate to: **`http://127.0.0.1:8000`** 🚀

---

## 🛠️ How it Works Under the Hood

```mermaid
graph TD
    User([User Browser]) -->|GET /| Home[Home / Landing Page]
    User -->|GET /dashboard| Dashboard[Analytics Charts Page]
    User -->|GET /predict| PredictForm[Interactive Form Page]
    User -->|POST /predict| Submit[Submit Inputs]
    
    subgraph FastAPI Backend
        Submit --> Validator[Parse & Validate Inputs]
        Validator --> DataFrame[Build Pandas DataFrame]
        DataFrame --> RandomForest[Random Forest Pipeline]
        RandomForest --> Inference[Calculate Usage_kWh Prediction]
    end
    
    Inference -->|Render Result| PredictForm
```

1.  **FastAPI** serves the HTML pages using Jinja2 templates.
2.  On launch, the server checks if the three analysis charts (`1.png`, `2.png`, `3.png`) exist in the `static/` directory. If they don't, it processes the dataset and draws them using Seaborn.
3.  When you fill out the prediction form and hit **Predict**, the values are sent to `/predict` via a `POST` request.
4.  The server processes the fields, feeds them into the pipeline (`model.joblib`), and renders the prediction result directly onto the prediction page.

---

## 📊 Feature Glossary (Form Fields Explained)

To make a prediction, the model expects a row of **14 inputs** (8 numerical and 6 categorical). Here is what each field means:

### Electrical Metrics (Numerical Inputs)
*   **Lagging / Leading Current Reactive Power (kVarh):** Reactive power is the "unused" power bouncing back and forth in AC circuits. This measures both lagging (inductive) and leading (capacitive) components.
*   **CO2 (tCO2):** Carbon emissions equivalent generated during plant operations.
*   **Lagging / Leading Current Power Factor (%):** Efficiency percentages showing how effectively electrical power is converted into useful work.
*   **NSM (Number of Seconds from Midnight):** Current time of day, represented as total seconds (ranges from `0` to `86400`).
*   **Hour:** The hour of the day (ranges from `0` to `23`).
*   **Power Factor Ratio:** A custom-engineered feature capturing the ratio of leading current power factor over lagging current power factor.

### Operational Context (Categorical Inputs)
*   **Load Type:** The operational state of the plant (`Light_Load`, `Medium_Load`, or `Maximum_Load`).
*   **Week Status:** Whether the day is a `Weekday` or `Weekend`.
*   **Day of Week:** The name of the day (e.g., `Monday`).
*   **Month:** The month of the year (e.g., `January`).
*   **Duplicate Mappings (`Day_Type` and `Day_of_Week_Name`):** Under-the-hood columns required by the pre-trained pipeline structure.

---

## 💡 Smart Design Details

### 1. Dual-Field Form Synchronization
The machine learning pipeline requires redundant features like `WeekStatus` & `Day_Type` and `Day_of_week` & `Day_of_Week_Name`. To prevent typos or logical mismatches, the input form contains JavaScript event listeners that sync them automatically:
```javascript
// Automatically mirrors "Day_of_week" selection to "Day_of_Week_Name" input
function syncDayOfWeek() {
    const daySelect = document.getElementById("Day_of_week");
    const dayNameInput = document.getElementById("Day_of_Week_Name");
    dayNameInput.value = daySelect.value;
}
```

### 2. FastAPI Form Aliases (Handling Naming Collisions)
Python variables cannot contain special characters like periods or parentheses (e.g., you cannot name a variable `Lagging_Current_Reactive.Power_kVarh` or `CO2(tCO2)`). However, the pre-trained pipeline requires the DataFrame columns to match those exact labels.

To solve this, FastAPI's **Form Alias** feature is used to bridge the gap:
```python
@app.post("/predict")
async def predict(
    request: Request,
    Lagging_Current_Reactive_Power_kVarh: float = Form(..., alias="Lagging_Current_Reactive.Power_kVarh"),
    CO2_tCO2: float = Form(..., alias="CO2(tCO2)"),
    # ...other fields
):
```
This allows the HTML form fields to submit parameters matching the machine learning columns, while the Python code processes them using valid variable names.

### 3. Matplotlib Non-Interactive Backend
To prevent thread conflicts and GUI errors when running FastAPI concurrently, the visualization engine is set to non-interactive `Agg` mode before rendering charts:
```python
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
```
This ensures chart drawing occurs safely in memory, preventing server crashes during concurrent user requests.

---

## 🛣️ API Route Map

| Route | Method | Purpose |
| :--- | :--- | :--- |
| `/` | `GET` | Displays the home page with an overview of the dashboard. |
| `/dashboard` | `GET` | Renders the analytics page, displaying the three generated Seaborn charts. |
| `/predict` | `GET` | Renders the predictive form with defaults already filled in. |
| `/predict` | `POST` | Processes form inputs, runs them through the pipeline, and shows the forecast result. |
