# ============================================================
# Steel Energy Consumption Prediction
# FastAPI Application
# AI/ML Internship - Week 3 Part 2
# ============================================================

import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import joblib
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Set non-interactive backend to avoid GUI threads
import matplotlib.pyplot as plt
import seaborn as sns

# Create FastAPI application
app = FastAPI(
    title="Steel Energy Consumption Prediction",
    description="FastAPI Dashboard for Energy Consumption Prediction",
    version="1.0"
)

# Configure Static Files
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Configure Templates
templates = Jinja2Templates(directory="templates")

# Load Saved Machine Learning Pipeline globally
try:
    pipeline = joblib.load("model.joblib")
    print("Model pipeline loaded successfully!")
except Exception as e:
    print(f"Error loading model.joblib: {e}")
    pipeline = None

# ============================================================
# Visualization Generation Function
# ============================================================
def generate_visualizations():
    static_dir = "static"
    # Check if visualizations exist
    if all(os.path.exists(os.path.join(static_dir, f"{i}.png")) for i in [1, 2, 3]):
        print("Charts already exist. Skipping generation.")
        return

    print("Generating EDA charts from dataset...")
    try:
        csv_path = "steel_energy_engineered.xls"
        if not os.path.exists(csv_path):
            print(f"Dataset {csv_path} not found. Cannot generate charts.")
            return

        df = pd.read_csv(csv_path)

        # Set Seaborn theme
        sns.set_theme(style="whitegrid")

        # 1. Bar chart: Average Energy (Usage_kWh) by Load_Type -> saved as static/1.png
        plt.figure(figsize=(8, 5))
        avg_load = df.groupby("Load_Type")["Usage_kWh"].mean().reset_index()
        avg_load = avg_load.sort_values("Usage_kWh", ascending=False)
        sns.barplot(data=avg_load, x="Load_Type", y="Usage_kWh", palette="coolwarm", hue="Load_Type", legend=False)
        plt.title("Average Energy Consumption by Load Type", fontsize=14, fontweight="bold", pad=15)
        plt.xlabel("Load Type", fontsize=12)
        plt.ylabel("Average Usage (kWh)", fontsize=12)
        plt.tight_layout()
        plt.savefig(os.path.join(static_dir, "1.png"), dpi=300)
        plt.close()

        # 2. Bar chart: Average Energy (Usage_kWh) by Hour -> saved as static/2.png
        plt.figure(figsize=(10, 5))
        avg_hour = df.groupby("Hour")["Usage_kWh"].mean().reset_index()
        sns.barplot(data=avg_hour, x="Hour", y="Usage_kWh", color="#3b82f6")
        plt.title("Average Energy Consumption by Hour", fontsize=14, fontweight="bold", pad=15)
        plt.xlabel("Hour of Day", fontsize=12)
        plt.ylabel("Average Usage (kWh)", fontsize=12)
        plt.tight_layout()
        plt.savefig(os.path.join(static_dir, "2.png"), dpi=300)
        plt.close()

        # 3. Correlation Heatmap of numerical features -> saved as static/3.png
        plt.figure(figsize=(10, 8))
        numeric_cols = [
            "Usage_kWh", "Lagging_Current_Reactive.Power_kVarh", "Leading_Current_Reactive_Power_kVarh",
            "CO2(tCO2)", "Lagging_Current_Power_Factor", "Leading_Current_Power_Factor", "NSM", "Hour", "Power_Factor_Ratio"
        ]
        # Only use columns that exist in the dataframe
        available_cols = [col for col in numeric_cols if col in df.columns]
        corr_matrix = df[available_cols].corr()
        
        sns.heatmap(corr_matrix, cmap="coolwarm", annot=True, fmt=".2f", linewidths=0.5)
        plt.title("Correlation Heatmap of Numerical Features", fontsize=14, fontweight="bold", pad=15)
        plt.tight_layout()
        plt.savefig(os.path.join(static_dir, "3.png"), dpi=300)
        plt.close()

        print("Charts generated successfully.")
    except Exception as e:
        print(f"Error generating charts: {e}")

# Generate charts on startup
generate_visualizations()

# ============================================================
# API Routes
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={}
    )

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={}
    )

@app.get("/predict", response_class=HTMLResponse)
async def predict_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="predict.html",
        context={
            "prediction": None,
            "error_msg": None
        }
    )

@app.post("/predict", response_class=HTMLResponse)
async def predict(
    request: Request,
    Lagging_Current_Reactive_Power_kVarh: float = Form(..., alias="Lagging_Current_Reactive.Power_kVarh"),
    Leading_Current_Reactive_Power_kVarh: float = Form(...),
    CO2_tCO2: float = Form(..., alias="CO2(tCO2)"),
    Lagging_Current_Power_Factor: float = Form(...),
    Leading_Current_Power_Factor: float = Form(...),
    NSM: int = Form(...),
    Hour: int = Form(...),
    Power_Factor_Ratio: float = Form(...),
    WeekStatus: str = Form(...),
    Day_of_week: str = Form(...),
    Load_Type: str = Form(...),
    Day_of_Week_Name: str = Form(...),
    Month: str = Form(...),
    Day_Type: str = Form(...)
):
    # Construct DataFrame with exactly the features required
    input_data = pd.DataFrame({
        "Lagging_Current_Reactive.Power_kVarh": [Lagging_Current_Reactive_Power_kVarh],
        "Leading_Current_Reactive_Power_kVarh": [Leading_Current_Reactive_Power_kVarh],
        "CO2(tCO2)": [CO2_tCO2],
        "Lagging_Current_Power_Factor": [Lagging_Current_Power_Factor],
        "Leading_Current_Power_Factor": [Leading_Current_Power_Factor],
        "NSM": [NSM],
        "Hour": [Hour],
        "Power_Factor_Ratio": [Power_Factor_Ratio],
        "WeekStatus": [WeekStatus],
        "Day_of_week": [Day_of_week],
        "Load_Type": [Load_Type],
        "Day_of_Week_Name": [Day_of_Week_Name],
        "Month": [Month],
        "Day_Type": [Day_Type]
    })

    prediction = None
    error_msg = None

    if pipeline is None:
        error_msg = "Model pipeline is not loaded. Please verify model.joblib is in the project root."
    else:
        try:
            # Pass data to the loaded pipeline
            pred_array = pipeline.predict(input_data)
            prediction = round(float(pred_array[0]), 3)
        except Exception as e:
            error_msg = f"Error during model prediction: {str(e)}"
            print(f"Prediction error details: {e}")

    # Return prediction directly on the same page below the form
    # Pass all input fields back to form to keep inputs filled for user convenience
    return templates.TemplateResponse(
        request=request,
        name="predict.html",
        context={
            "prediction": prediction,
            "error_msg": error_msg,
            "inputs": {
                "Lagging_Current_Reactive_Power_kVarh": Lagging_Current_Reactive_Power_kVarh,
                "Leading_Current_Reactive_Power_kVarh": Leading_Current_Reactive_Power_kVarh,
                "CO2_tCO2": CO2_tCO2,
                "Lagging_Current_Power_Factor": Lagging_Current_Power_Factor,
                "Leading_Current_Power_Factor": Leading_Current_Power_Factor,
                "NSM": NSM,
                "Hour": Hour,
                "Power_Factor_Ratio": Power_Factor_Ratio,
                "WeekStatus": WeekStatus,
                "Day_of_week": Day_of_week,
                "Load_Type": Load_Type,
                "Day_of_Week_Name": Day_of_Week_Name,
                "Month": Month,
                "Day_Type": Day_Type
            }
        }
    )