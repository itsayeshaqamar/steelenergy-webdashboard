# ============================================================
# Generate EDA Charts for FastAPI Dashboard
# AI/ML Internship - Week 3 Part 2
# ============================================================

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ------------------------------------------------------------
# Create images folder if it does not exist
# ------------------------------------------------------------

os.makedirs("static/images", exist_ok=True)

# ------------------------------------------------------------
# Load Dataset
# ------------------------------------------------------------

df = pd.read_csv("steel_energy_engineered.xls")

# ------------------------------------------------------------
# Convert date column
# ------------------------------------------------------------

df["date"] = pd.to_datetime(df["date"])

# ============================================================
# Chart 1 - Average Energy Consumption by Hour
# ============================================================

hourly = df.groupby("Hour")["Usage_kWh"].mean()

plt.figure(figsize=(10,5))
plt.plot(hourly.index, hourly.values, marker="o")
plt.title("Average Energy Consumption by Hour")
plt.xlabel("Hour")
plt.ylabel("Average Usage (kWh)")
plt.grid(True)

plt.savefig("static/2.png", dpi=300)
plt.close()

# ============================================================
# Chart 2 - Average Energy Consumption by Load Type
# ============================================================

plt.figure(figsize=(7,5))

sns.barplot(
    data=df,
    x="Load_Type",
    y="Usage_kWh"
)

plt.title("Average Energy Consumption by Load Type")
plt.xlabel("Load Type")
plt.ylabel("Average Usage (kWh)")

plt.savefig("static/1.png", dpi=300)
plt.close()

# ============================================================
# Chart 3 - Correlation Heatmap
# ============================================================

numeric_df = df.select_dtypes(include=["number"])

plt.figure(figsize=(10,8))

sns.heatmap(
    numeric_df.corr(),
    cmap="coolwarm",
    annot=True,
    fmt=".2f"
)

plt.title("Correlation Heatmap")

plt.savefig("static/3.png", dpi=300)
plt.close()

print("Charts generated successfully!")