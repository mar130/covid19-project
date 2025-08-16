COVID-19 Global Data Tracker
Overview
The COVID-19 Global Data Tracker is a Python script that analyzes global COVID-19 data from the Our World in Data dataset. It processes cases, deaths, and vaccinations for Ethiopia, India, United States, and Kenya, generating visualizations and a summary report. Designed for an online training submission, the script runs in Visual Studio Code (VS Code).
Objectives
Load and clean COVID-19 dataset.
Analyze trends in cases, deaths, and vaccinations.
Compare metrics across selected countries.
Generate line charts, bar charts, and an optional choropleth map.
Produce a report with key insights.
Project Files
covid19_global_data_tracker.py: Main script for data processing, analysis, visualization, and reporting.
owid-covid-data.csv: Input dataset, located at C:/Users/Marye/Desktop/python_module/owid-covid-data/owid-covid-data.csv.
outputs/: Directory containing generated charts, optional map, and report.
Requirements
Software
Python 3.7 or higher
Visual Studio Code with Python extension
Python Libraries
Required: pandas, numpy, matplotlib
Optional: plotly (for choropleth map)
Install via pip:
pip install pandas numpy matplotlib plotly
Dataset
File: owid-covid-data.csv
Path: C:/Users/Marye/Desktop/python_module/owid-covid-data/owid-covid-data.csv
Source: Our World in Data
Setup and Execution
Prepare Files:
Save covid19_global_data_tracker.py in your project directory (e.g., C:/Users/Marye/Desktop/python_module/).
Ensure owid-covid-data.csv is at C:/Users/Marye/Desktop/python_module/owid-covid-data/owid-covid-data.csv.
Install Dependencies:
Open VS Code terminal (Ctrl+`).
Install libraries:
pip install pandas numpy matplotlib plotly
If omitting the choropleth map, skip plotly:
pip install pandas numpy matplotlib
Run the Script:
Open covid19_global_data_tracker.py in VS Code.
Right-click and select "Run Python File in Terminal" or run:
python covid19_global_data_tracker.py
Outputs
The script generates the following in the outputs/ directory:
Charts (PNG):
total_cases.png: Total cases over time.
total_deaths.png: Total deaths over time.
daily_cases.png: Daily new cases.
bar_total_cases.png: Total cases by country.
vaccinations.png: Cumulative vaccinations.
bar_vaccinated.png: Percentage of population fully vaccinated.
Optional Map (if Plotly installed):
world_map.html: Choropleth map of global vaccination rates or cases.
Report:
report_summary_YYYYMMDD_HHMM.txt: Key insights (e.g., highest cases, vaccination rates).
Sample Console Output
Plotly available: True
Using dataset: C:/Users/Marye/Desktop/python_module/owid-covid-data/owid-covid-data.csv
Rows: [number] | Columns: [number]
Date range: [start_date] → [end_date]
Analyzing countries: ['Ethiopia', 'India', 'Kenya', 'United States']
Key Insights:
- [Country] leads in % fully vaccinated at [X.X]%.
- [Country] has the highest total cases at [X,XXX,XXX].
- [Country] has the highest case fatality rate at [X.XX]%.
Report saved to: outputs/report_summary_20250816_1636.txt
All charts saved in 'outputs' directory. Project complete!
Troubleshooting
FileNotFoundError:
Ensure owid-covid-data.csv is at the specified path.
Update DATA_PATH in the script if the file is elsewhere:
DATA_PATH = r"path/to/your/owid-covid-data.csv"
ModuleNotFoundError:
Install missing libraries (see "Requirements").
Verify Python interpreter in VS Code (Ctrl+Shift+P > "Python: Select Interpreter").
ValueError: None of the selected COUNTRIES found:
Check country names:
import pandas as pd
df = pd.read_csv("C:/Users/Marye/Desktop/python_module/owid-covid-data/owid-covid-data.csv")
print(sorted(df["location"].unique()))
Update COUNTRIES list if needed (e.g., ["USA"] instead of ["United States"]).
Empty Plots:
Verify data for selected countries:
print(df[df["location"].isin(["Ethiopia", "India", "United States", "Kenya"])][["location", "total_cases"]])
