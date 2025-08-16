# covid19_global_data_tracker.py

# COVID-19 Global Data Tracker (Python Script)
# Author: Marye 
# Description:
#   This script loads the Our World in Data COVID-19 dataset from a local file,
#   cleans it, analyzes trends, generates charts, and writes a summary report.
#   It is designed to run in VS Code with required libraries installed.
#   Required libraries: pandas, numpy, matplotlib, plotly (optional for map).
#   Install via pip if needed: pip install pandas numpy matplotlib plotly


import os
import warnings
from datetime import datetime

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Optional: Plotly for choropleth map (will skip if missing)
try:
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False
    print("Plotly not installed. Skipping choropleth map.")

# Configurations
DATA_PATH = r"C:/Users/Marye/Desktop/python_module/owid-covid-data.csv"  # Local file path
COUNTRIES = ["Ethiopia", "India", "United States", "Kenya"]
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams["figure.figsize"] = (10, 5)
plt.rcParams["axes.grid"] = True
warnings.filterwarnings("ignore")  # Suppress warnings for cleaner output

print("Plotly available:", HAS_PLOTLY)
print("Using dataset:", DATA_PATH)

# -------------------------------
# Helper Functions
# -------------------------------
def line_plot(df_in, x, y, hue, title, ylabel, save_name):
    plt.figure()
    for name, g in df_in.groupby(hue):
        plt.plot(g[x], g[y], label=name)
    plt.title(title)
    plt.xlabel(x.capitalize())
    plt.ylabel(ylabel)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, save_name), dpi=150)
    plt.close()


def summarize_insights(country_df):
    latest = country_df.sort_values("date").groupby("location").tail(1).copy()
    insights = []

    # Fastest vaccination
    if "pct_people_fully_vaccinated" in latest.columns and not latest["pct_people_fully_vaccinated"].isna().all():
        top_vax = latest.sort_values("pct_people_fully_vaccinated", ascending=False).iloc[0]
        if not pd.isna(top_vax["pct_people_fully_vaccinated"]):
            insights.append(f"{top_vax['location']} leads in % fully vaccinated at {top_vax['pct_people_fully_vaccinated']:.1f}%.")

    # Highest cases
    if "total_cases" in latest.columns and not latest["total_cases"].isna().all():
        top_cases = latest.sort_values("total_cases", ascending=False).iloc[0]
        if not pd.isna(top_cases["total_cases"]):
            insights.append(f"{top_cases['location']} has the highest total cases at {int(top_cases['total_cases']):,}.")

    # Highest CFR
    if "case_fatality_rate" in latest.columns and not latest["case_fatality_rate"].isna().all():
        top_cfr = latest.sort_values("case_fatality_rate", ascending=False).iloc[0]
        if not pd.isna(top_cfr["case_fatality_rate"]):
            insights.append(f"{top_cfr['location']} has the highest case fatality rate at {top_cfr['case_fatality_rate']*100:.2f}%.")

    if not insights:
        insights.append("No valid data available for insights.")
    return insights


# -------------------------------
# 1. Load Data
# -------------------------------
if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"Dataset not found at: {DATA_PATH}. Please ensure the file exists.")
df = pd.read_csv(DATA_PATH)
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# Check for invalid dates
nat_count = df["date"].isna().sum()
if nat_count > 0:
    print(f"Warning: {nat_count} rows have invalid dates (converted to NaT).")

print("Rows:", len(df), "| Columns:", len(df.columns))
print("Date range:", df["date"].min(), "→", df["date"].max())
# Validate required columns
required_cols = ["iso_code", "location", "date", "total_cases", "total_deaths"]
missing_cols = [col for col in required_cols if col not in df.columns]
if missing_cols:
    raise ValueError(f"Missing required columns: {missing_cols}")

# -------------------------------
# 2. Clean Data
# -------------------------------
country_df = df[~df["iso_code"].str.startswith("OWID")].copy()

existing = sorted(set(country_df["location"]).intersection(COUNTRIES))
if not existing:
    raise ValueError("None of the selected COUNTRIES found in dataset.")
print("Analyzing countries:", existing)

country_df = country_df[country_df["location"].isin(existing)].copy()
country_df = country_df.sort_values(["location", "date"]).reset_index(drop=True)

# Fill missing numeric values
num_cols = country_df.select_dtypes(include=[np.number]).columns.tolist()
country_df[num_cols] = country_df.groupby("location")[num_cols].ffill().bfill()

# Fix negative values and log warnings
for c in ["total_cases", "total_deaths", "total_vaccinations", "people_vaccinated", "people_fully_vaccinated", "total_boosters"]:
    if c in country_df.columns:
        neg_count = (country_df[c] < 0).sum()
        if neg_count > 0:
            print(f"Warning: Replaced {neg_count} negative values in {c} with NaN.")
        country_df.loc[country_df[c] < 0, c] = np.nan
        country_df[c] = country_df.groupby("location")[c].ffill().bfill()

# Case Fatality Rate
if "total_cases" in country_df.columns and "total_deaths" in country_df.columns:
    country_df["case_fatality_rate"] = np.where(
        country_df["total_cases"] > 0,
        country_df["total_deaths"] / country_df["total_cases"],
        np.nan,
    )

# Vaccination %
if "people_vaccinated" in country_df.columns and "population" in country_df.columns:
    country_df["pct_people_vaccinated"] = 100 * country_df["people_vaccinated"] / country_df["population"]
if "people_fully_vaccinated" in country_df.columns and "population" in country_df.columns:
    country_df["pct_people_fully_vaccinated"] = 100 * country_df["people_fully_vaccinated"] / country_df["population"]
if "total_boosters" in country_df.columns and "population" in country_df.columns:
    country_df["boosters_per_100"] = 100 * country_df["total_boosters"] / country_df["population"]

# -------------------------------
# 3. EDA Charts
# -------------------------------
if "total_cases" in country_df.columns and not country_df["total_cases"].isna().all():
    line_plot(country_df, "date", "total_cases", "location", "Total Cases Over Time", "Total cases", "total_cases.png")

if "total_deaths" in country_df.columns and not country_df["total_deaths"].isna().all():
    line_plot(country_df, "date", "total_deaths", "location", "Total Deaths Over Time", "Total deaths", "total_deaths.png")

metric = "new_cases_smoothed" if "new_cases_smoothed" in country_df.columns else "new_cases"
if metric in country_df.columns and not country_df[metric].isna().all():
    line_plot(country_df, "date", metric, "location", "Daily New Cases", "New cases", "daily_cases.png")

# Bar chart for total cases
latest = country_df.sort_values("date").groupby("location").tail(1)
if "total_cases" in latest.columns and not latest["total_cases"].isna().all():
    plt.figure()
    plt.bar(latest["location"], latest["total_cases"])
    plt.title("Total Cases (Selected Countries)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "bar_total_cases.png"), dpi=150)
    plt.close()

# -------------------------------
# 4. Vaccination Charts
# -------------------------------
if "total_vaccinations" in country_df.columns and not country_df["total_vaccinations"].isna().all():
    line_plot(country_df, "date", "total_vaccinations", "location", "Cumulative Vaccinations", "Total vaccinations", "vaccinations.png")
    if "pct_people_fully_vaccinated" in latest.columns and not latest["pct_people_fully_vaccinated"].isna().all():
        plt.figure()
    plt.bar(latest["location"], latest["pct_people_fully_vaccinated"])
    plt.title("% Population Fully Vaccinated")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "bar_vaccinated.png"), dpi=150)
    plt.close()

# -------------------------------
# 5. Optional Map
# -------------------------------
if HAS_PLOTLY:
    latest_global = df[~df["iso_code"].str.startswith("OWID")].copy()
    latest_global = latest_global.sort_values("date").groupby("iso_code").tail(1)

    metric = "people_fully_vaccinated_per_hundred" if "people_fully_vaccinated_per_hundred" in latest_global.columns else "total_cases"
    if metric in latest_global.columns:
        fig = px.choropleth(latest_global, locations="iso_code", color=metric, hover_name="location", color_continuous_scale="Viridis")
        fig.update_layout(title=f"World Map - {metric.replace('_',' ').title()}")
        fig.write_html(os.path.join(OUTPUT_DIR, "world_map.html"))
        print("World map saved to outputs/world_map.html")

# -------------------------------
# 6. Insights & Report
# -------------------------------
insights = summarize_insights(country_df)
print("\nKey Insights:")
for i in insights:
    print("-", i)

# Save report with timestamp to avoid overwriting
timestamp = datetime.now().strftime("%Y%m%d_%H%M")
report_path = os.path.join(OUTPUT_DIR, f"report_summary_{timestamp}.txt")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("COVID-19 Global Data Tracker — Summary Report\n")
    f.write(f"Generated: {datetime.now():%Y-%m-%d %H:%M}\n\n")
    f.write("Key Insights:\n")
    for i in insights:
        f.write(f"- {i}\n")

print(f"\nReport saved to: {report_path}")
print("All charts saved in 'outputs' directory. Project complete!")