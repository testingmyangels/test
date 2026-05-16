import pandas as pd
import numpy as np

# Input and output files
INPUT_FILE = "SP500_original.csv"
OUTPUT_FILE = "sp500_final.csv"

# Load original dataset
df = pd.read_csv(INPUT_FILE)

# Remove completely empty rows at the end of the file
df = df.dropna(how="all").copy()

# Convert Date column to datetime
df["Date"] = pd.to_datetime(df["Date"])

# Fill missing technical indicators caused by rolling-window calculations
# Example: SMA_200 is missing early on because it needs 200 days of data
technical_cols = [
    "Volatility_21D", "SMA_7", "SMA_21", "SMA_50", "SMA_200",
    "EMA_12", "EMA_26", "MACD", "MACD_Signal", "MACD_Hist",
    "RSI_14", "BB_Upper", "BB_Mid", "BB_Lower", "BB_Width", "ATR_14"
]

df[technical_cols] = df[technical_cols].bfill().ffill()

# First day has no previous day return, so set it to 0
df["Daily_Return_Pct"] = df["Daily_Return_Pct"].fillna(0)

# Fix zero volume day by replacing it with the average of surrounding days
zero_volume_rows = df[df["Volume"] == 0].index

for idx in zero_volume_rows:
    previous_volume = df.loc[idx - 1, "Volume"]
    next_volume = df.loc[idx + 1, "Volume"]
    df.loc[idx, "Volume"] = int((previous_volume + next_volume) / 2)

# Create target for linear regression: tomorrow's percent return
df["Next_Day_Return"] = ((df["Close"].shift(-1) - df["Close"]) / df["Close"]) * 100

# Create target for logistic regression: 1 if price goes up tomorrow, else 0
df["Price_Direction"] = (df["Close"].shift(-1) > df["Close"]).astype(int)

# Create simple price movement feature
df["Price_Change"] = df["Close"] - df["Open"]

# Create volatility category using the median as the cutoff
median_volatility = df["Volatility_21D"].median()

df["Volatility_Indicator"] = np.where(
    df["Volatility_21D"] > median_volatility,
    "High",
    "Low"
)

# Keep only the most useful columns for analysis/modeling
final_columns = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume",
    "Daily_Return_Pct",
    "SMA_50",
    "SMA_200",
    "RSI_14",
    "Volatility_21D",
    "Next_Day_Return",
    "Price_Direction",
    "Price_Change",
    "Volatility_Indicator"
]

df_final = df[final_columns].copy()

# Save cleaned final dataset
df_final.to_csv(OUTPUT_FILE, index=False)

print("Finished cleaning dataset.")
print(f"Original rows after removing empty rows: {len(df)}")
print(f"Final dataset shape: {df_final.shape}")
print(f"Saved as: {OUTPUT_FILE}")