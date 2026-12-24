
import pandas as pd

file_path = "data/historical_weather_aqi.csv"

df = pd.read_csv(file_path)

print("\nDATASET INFORMATION")
print("-------------------")

print("Dataset shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nFirst 5 records:")
print(df.head())

print("\nData inspection completed!")
