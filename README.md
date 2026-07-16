# Steel Industry Energy Consumption Prediction & Analytics Dashboard

An industrial IoT analytics dashboard and predictive web application. This project serves a trained `RandomForestRegressor` pipeline using **FastAPI** to forecast steel plant energy consumption (`Usage_kWh`) based on real-time electrical metrics, temporal characteristics, and plant load statuses.

---

## 📁 Project Structure

```text
project_root/
│-- main.py                    # FastAPI server, EDA generators & ML prediction routes
│-- model.joblib               # Trained Random Forest regression pipeline (Saved model)
│-- requirements.txt           # Python library dependencies list
│-- steel_energy_engineered.xls# Engineered steel plant dataset (CSV format)
│-- static/                    # Static assets served by the application
│   ├── 1.png                  # Energy consumption by load type chart
│   ├── 2.png                  # Hourly energy consumption trend line/bar chart
│   └── 3.png                  # Correlation matrix heatmap of numerical features
│-- templates/                 # Jinja2 HTML page templates
│   ├── home.html              # Modern landing & project welcome page
│   ├── dashboard.html         # Responsive EDA metrics visualizer
│   └── predict.html           # Interactive model prediction form & display
```

---

## ⚡ Key Features

1. **Global Model Integration**: Loads the pre-trained `model.joblib` pipeline into memory on startup for low-latency predictions.
2. **On-Demand EDA Generation**: Automatically analyzes the source dataset (`steel_energy_engineered.xls`) and generates three analytics charts if they are missing or deleted.
3. **Optimized User Experience**:
   - **Form Synced inputs**: The interface contains dual-synchronized categorical selects (e.g. `Day_of_week` with `Day_of_Week_Name`, and `WeekStatus` with `Day_Type`). Users only need to input the values once, and a JavaScript helper synchronizes the fields in the background.
   - **Pre-populated Defaults**: The prediction form is pre-filled with standard inputs to allow instant test runs.
4. **Premium Visual Styling**: Modern dark Slate theme with a glassmorphic design system, linear gradients, hover micro-animations, and responsive layout.

---

## 📊 Feature Specifications

The model pipeline receives a single-row Pandas DataFrame containing exactly **14 features** (8 numerical, 6 categorical):

### Numerical Inputs
* `Lagging_Current_Reactive.Power_kVarh` — Lagging reactive power (kVarh)
* `Leading_Current_Reactive_Power_kVarh` — Leading reactive power (kVarh)
* `CO2(tCO2)` — CO2 emission equivalent (tCO2)
* `Lagging_Current_Power_Factor` — Lagging power factor percentage (%)
* `Leading_Current_Power_Factor` — Leading power factor percentage (%)
* `NSM` — Number of Seconds from Midnight (0 - 86400)
* `Hour` — Hour of day (0 - 23)
* `Power_Factor_Ratio` — Power Factor Ratio index

### Categorical Inputs
* `WeekStatus` — Weekday or Weekend status
* `Day_of_week` — Specific day of the week name
* `Load_Type` — Light_Load, Medium_Load, or Maximum_Load
* `Day_of_Week_Name` — Day of week duplicate mapping
* `Month` — Month of the year (January - December)
* `Day_Type` — Day type mapping matching WeekStatus

---

## 🚀 Installation & Running Locally

### 1. Prerequisite Checks
Ensure you have Python 3.9+ installed on your computer.

### 2. Setup Virtual Environment
Create and activate a virtual environment to isolate the project dependencies:

```powershell
# Create venv
python -m venv .venv

# Activate venv (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Activate venv (Windows Command Prompt)
.venv\Scripts\activate.bat

# Activate venv (Linux/macOS)
source .venv/bin/activate
```

### 3. Install Dependencies
Install all library requirements from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Run the Application
Start the FastAPI server via Uvicorn with auto-reload:

```bash
uvicorn main:app --reload
```

Open your browser and navigate to: **`http://127.0.0.1:8000`**

---

## 🛣️ API Endpoints

* **`GET /` (Home)**: Displays the application introduction, project details, and interactive links to navigation.
* **`GET /dashboard` (Analytics)**: Embeds the three generated EDA charts (`1.png`, `2.png`, and `3.png`) in a clean, modern card layout.
* **`GET /predict` (Prediction Form)**: Renders the input parameters page for energy estimations.
* **`POST /predict` (Prediction Inference)**: Accepts form inputs, processes them through the Random Forest pipeline, and displays the prediction (e.g. `3.22 kWh`) directly on the same page.
