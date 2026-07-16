# Technical Documentation - Steel Industry Energy Consumption Prediction

This document provides deep technical details regarding the FastAPI application architecture, the Random Forest model schema, data visualization generation, and form mapping strategies.

---

## 🛠️ System Architecture

The application is structured into a lightweight backend served by **FastAPI** and a clean frontend using **Jinja2 templates** with customized styling.

```mermaid
graph TD
    User([User Browser]) -->|GET /| HomeRoute[Home Page]
    User -->|GET /dashboard| DashboardRoute[Dashboard Page]
    User -->|GET /predict| PredictRoute[Prediction Page]
    User -->|POST /predict| SubmitForm[Submit Inputs]
    
    subgraph FastAPI Backend
        SubmitForm --> ParseForm[Form Parser & Validator]
        ParseForm --> AlignDF[Create Pandas DataFrame]
        AlignDF --> MLModel[Random Forest Pipeline]
        MLModel --> PredictOutput[Predict usage_kWh]
    end
    
    PredictOutput -->|Render result| PredictRoute
```

---

## 🤖 Machine Learning Model & Pipeline

### Pipeline Composition
The saved `model.joblib` pipeline contains a ColumnTransformer preprocessing step followed by a RandomForestRegressor estimator:
1. **ColumnTransformer**:
   - **Categorical Encoder**: A `OneHotEncoder(handle_unknown='ignore')` applied to the columns: `['Load_Type', 'Day_of_Week_Name', 'Month', 'Day_Type']`.
   - **Numerical Passthrough**: A passthrough transformer that leaves the numerical features intact.
2. **Regressor**: A pre-trained `RandomForestRegressor` trained on `Usage_kWh` as the target variable.

### Input Features & Alignment
To execute predictions without shape or encoder errors, the input dataframe must contain the following features in any order, with the exact types specified:

| Feature Name | Type | Description | Example Value |
| :--- | :--- | :--- | :--- |
| `Lagging_Current_Reactive.Power_kVarh` | `float` | Lagging reactive current power | `2.95` |
| `Leading_Current_Reactive_Power_kVarh` | `float` | Leading reactive current power | `0.00` |
| `CO2(tCO2)` | `float` | Equivalent carbon emissions | `0.00` |
| `Lagging_Current_Power_Factor` | `float` | Lagging power factor ratio | `73.21` |
| `Leading_Current_Power_Factor` | `float` | Leading power factor ratio | `100.00` |
| `NSM` | `int` | Number of seconds from midnight | `900` |
| `Hour` | `int` | Hour of the day (0-23) | `0` |
| `Power_Factor_Ratio` | `float` | Power factor efficiency ratio | `1.366` |
| `WeekStatus` | `str` | Type of week status (`Weekday`, `Weekend`) | `Weekday` |
| `Day_of_week` | `str` | Day name (`Monday` to `Sunday`) | `Monday` |
| `Load_Type` | `str` | Plant loading (`Light_Load`, `Medium_Load`, `Maximum_Load`) | `Light_Load` |
| `Day_of_Week_Name` | `str` | Duplicate mapping of day of week | `Monday` |
| `Month` | `str` | Month of year (`January` to `December`) | `January` |
| `Day_Type` | `str` | Duplicate mapping of week status | `Weekday` |

---

## ⚡ Backend Implementation Details (`main.py`)

### 1. Handling Invalid Variable Characters via FastAPI Form Aliases
Python variable names cannot contain periods (`.`) or parentheses (`()`). However, the pre-trained pipeline requires the DataFrame columns to match `Lagging_Current_Reactive.Power_kVarh` and `CO2(tCO2)` exactly. 

To bridge this gap, FastAPI's `alias` property is utilized within the form parameter definitions:
```python
@app.post("/predict")
async def predict(
    request: Request,
    Lagging_Current_Reactive_Power_kVarh: float = Form(..., alias="Lagging_Current_Reactive.Power_kVarh"),
    CO2_tCO2: float = Form(..., alias="CO2(tCO2)"),
    # ...other fields
):
```
FastAPI parses the request data using the `alias` keys, matching the names sent by the HTML form, and binds them to the valid python variables.

### 2. Pandas DataFrame Alignment
The bound variables are then mapped directly to keys containing the exact names the model expects when constructing the DataFrame:
```python
input_data = pd.DataFrame({
    "Lagging_Current_Reactive.Power_kVarh": [Lagging_Current_Reactive_Power_kVarh],
    "CO2(tCO2)": [CO2_tCO2],
    # ...other fields
})
```

---

## 📊 Matplotlib Visualization Engine
To prevent thread conflicts and GUI errors when running FastAPI concurrently, the Matplotlib backend is set to non-interactive `Agg` mode before importing pyplot:
```python
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
```
This ensures chart rendering is performed safely in memory. The generated charts are:
- **`static/1.png`**: Average Usage (kWh) grouped by `Load_Type` (using a Seaborn bar plot).
- **`static/2.png`**: Average Usage (kWh) grouped by `Hour` (using a Seaborn bar plot).
- **`static/3.png`**: Heatmap correlation matrix of numerical variables.

---

## 🎨 UI Synchronization Helpers
To guarantee correct inputs and avoid validation discrepancies, `templates/predict.html` includes JavaScript event listeners that automatically synchronize duplicate input fields:
- When a user changes the value of **Day of Week** (`Day_of_week`), JavaScript updates the value of the hidden input `Day_of_Week_Name`.
- When a user changes the value of **Week Status** (`WeekStatus`), JavaScript updates the value of the hidden input `Day_Type`.

```javascript
function syncDayOfWeek() {
    const dayOfweekSelect = document.getElementById("Day_of_week");
    const dayOfWeekNameInput = document.getElementById("Day_of_Week_Name");
    dayOfWeekNameInput.value = dayOfweekSelect.value;
}
```
This keeps the form clean, readable, and prevents prediction errors.
