
import pandas as pd
import numpy as np

from sklearn.model_selection import TimeSeriesSplit
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


# ==========================================
# 1. Load Dataset
# ==========================================

DATA_PATH = "data/karachi_aqi_hourly_cleaned.csv"

df = pd.read_csv(DATA_PATH)

df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

df = df.sort_values("timestamp")
df = df.drop_duplicates(subset=["timestamp"])

# Use only 2024 data
df = df[df["timestamp"] < "2025-01-01"]

# Keep only genuine AQI observations
df = df[df["was_missing"] == False].copy()

df = df.set_index("timestamp")

df["aqi"] = pd.to_numeric(df["aqi"], errors="coerce")

df = df.dropna(subset=["aqi"])


# ==========================================
# 2. Create Historical Features
# ==========================================

# Previous genuine observations
df["aqi_lag_1"] = df["aqi"].shift(1)
df["aqi_lag_3"] = df["aqi"].shift(3)
df["aqi_lag_24"] = df["aqi"].shift(24)

# Rolling averages using past observations only
df["aqi_rolling_3"] = (
    df["aqi"].shift(1).rolling(3).mean()
)

df["aqi_rolling_24"] = (
    df["aqi"].shift(1).rolling(24).mean()
)

# Time features
df["hour"] = df.index.hour
df["day_of_week"] = df.index.day_of_week
df["month"] = df.index.month

# Time elapsed since previous genuine observation
df["elapsed_hours"] = (
    df.index.to_series().diff().dt.total_seconds() / 3600
)


# ==========================================
# 3. Select Features
# ==========================================

features = [
    "aqi_lag_1",
    "aqi_lag_3",
    "aqi_lag_24",
    "aqi_rolling_3",
    "aqi_rolling_24",
    "hour",
    "day_of_week",
    "month",
    "elapsed_hours",
]

df = df.dropna(subset=features + ["aqi"])

X = df[features]
y = df["aqi"]


# ==========================================
# 4. Time Series Cross Validation
# ==========================================

tscv = TimeSeriesSplit(n_splits=5, gap=24)

model_scores = []
baseline_scores = []

fold = 1

for train_index, test_index in tscv.split(X):

    X_train = X.iloc[train_index]
    X_test = X.iloc[test_index]

    y_train = y.iloc[train_index]
    y_test = y.iloc[test_index]

    # Train model
    model = HistGradientBoostingRegressor(
        max_iter=100,
        learning_rate=0.1,
        max_leaf_nodes=15,
        random_state=42
    )

    model.fit(X_train, y_train)

    # Model predictions
    predictions = model.predict(X_test)

    # Persistence baseline
    baseline_predictions = X_test["aqi_lag_1"]

    # Calculate MAE
    model_mae = mean_absolute_error(
        y_test, predictions
    )

    baseline_mae = mean_absolute_error(
        y_test, baseline_predictions
    )

    # Calculate RMSE
    model_rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(y_test, baseline_predictions)
    )

    model_scores.append((model_mae, model_rmse))
    baseline_scores.append((baseline_mae, baseline_rmse))

    print(f"\nFold {fold}")

    print("Model MAE:", round(model_mae, 4))
    print("Model RMSE:", round(model_rmse, 4))

    print("Baseline MAE:", round(baseline_mae, 4))
    print("Baseline RMSE:", round(baseline_rmse, 4))

    fold += 1


# ==========================================
# 5. Final Results
# ==========================================

model_avg_mae = np.mean([s[0] for s in model_scores])
model_avg_rmse = np.mean([s[1] for s in model_scores])

baseline_avg_mae = np.mean([s[0] for s in baseline_scores])
baseline_avg_rmse = np.mean([s[1] for s in baseline_scores])

print("\n========== FINAL RESULTS ==========")

print("\nHistGradientBoosting Model")
print("Average MAE:", round(model_avg_mae, 4))
print("Average RMSE:", round(model_avg_rmse, 4))

print("\nPersistence Baseline")
print("Average MAE:", round(baseline_avg_mae, 4))
print("Average RMSE:", round(baseline_avg_rmse, 4))

if model_avg_mae < baseline_avg_mae:
    print("\nModel performs better than baseline.")
else:
    print("\nBaseline performs better than or equal to model.")


# ==========================================
# 6. Dataset Information
# ==========================================

print("\n========== DATASET INFORMATION ==========")

print("Genuine AQI observations:", len(df))
print("Evaluation target: Genuine AQI observations")
print("Evaluation period: 2024")
print("Validation: 5-Fold Time Series Cross-Validation")
