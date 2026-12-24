
import pandas as pd

input_file = "data/historical_weather_aqi.csv"
output_file = "data/cleaned_weather_aqi.csv"

# Load dataset
df = pd.read_csv(input_file)

# Convert timestamp
df["timestamp"] = pd.to_datetime(
    df["timestamp"], utc=True
)

# Sort records by time
df = df.sort_values("timestamp")

# Remove exact duplicate rows
df = df.drop_duplicates()

# Save cleaned dataset
df.to_csv(output_file, index=False)

print("\nDATA PREPARATION COMPLETED")
print("--------------------------")
print(f"Total records: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print(f"Missing values: {df.isnull().sum().sum()}")
print(f"Saved file: {output_file}")
