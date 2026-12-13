"""
wrangling_tasks.py — Production Data Wrangling with Pandas at Scale
Data Science Club (DSC KLE) — Sprint Challenge Week 3
"""

from typing import Tuple
import pandas as pd
import numpy as np

# ==============================================================================
# RECRUIT IDENTIFIER
# ==============================================================================

STUDENT_USN = "01FE25BCS384"


# ==============================================================================
# TASK 1: MEMORY OPTIMIZATION
# ==============================================================================

def optimize_memory(df: pd.DataFrame) -> Tuple[pd.DataFrame, float]:

    optimized_df = df.copy()

    initial_memory = optimized_df.memory_usage(deep=True).sum()

    # Downcast floating-point columns
    for column in ["temperature", "voltage"]:
        if column in optimized_df.columns:
            optimized_df[column] = optimized_df[column].astype("float32")

    # Downcast integer column
    if "error_code" in optimized_df.columns:
        optimized_df["error_code"] = optimized_df["error_code"].astype("int16")

    # Convert string columns to categorical
    for column in ["status", "operating_mode"]:
        if column in optimized_df.columns:
            optimized_df[column] = optimized_df[column].astype("category")

    optimized_memory = optimized_df.memory_usage(deep=True).sum()

    percentage_reduction = (
        (initial_memory - optimized_memory) / initial_memory
    ) * 100

    return optimized_df, float(percentage_reduction)


# ==============================================================================
# TASK 2: CLEANING AND GROUPBY IMPUTATION
# ==============================================================================

def clean_and_impute(df: pd.DataFrame) -> pd.DataFrame:

    cleaned_df = df.copy()

    # Parse timestamps
    cleaned_df["timestamp"] = pd.to_datetime(
        cleaned_df["timestamp"],
        format="mixed"
    )

    # Normalize status
    cleaned_df["status"] = (
        cleaned_df["status"].astype("string").str.upper()
    )

    # Remove duplicate records
    cleaned_df = cleaned_df.drop_duplicates().copy()

    # Temperature: forward-fill within each device
    cleaned_df["temperature"] = (
        cleaned_df.groupby("device_id")["temperature"].ffill()
    )

    # Fill remaining leading NaNs with overall median
    temperature_median = cleaned_df["temperature"].median()

    cleaned_df["temperature"] = (
        cleaned_df["temperature"].fillna(temperature_median)
    )

    # Voltage: fill using device-specific median
    device_voltage_median = (
        cleaned_df.groupby("device_id")["voltage"].transform("median")
    )

    cleaned_df["voltage"] = cleaned_df["voltage"].fillna(
        device_voltage_median
    )

    # Fallback for devices with no available voltage readings
    cleaned_df["voltage"] = cleaned_df["voltage"].fillna(
        cleaned_df["voltage"].median()
    )

    # Ensure remaining missing values are handled
    for column in cleaned_df.columns:

        if cleaned_df[column].isna().any():

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                cleaned_df[column] = cleaned_df[column].fillna(
                    cleaned_df[column].median()
                )
            else:
                mode_values = cleaned_df[column].mode()

                if not mode_values.empty:
                    cleaned_df[column] = cleaned_df[column].fillna(
                        mode_values.iloc[0]
                    )

    return cleaned_df


# ==============================================================================
# TASK 3: DEVICE SUMMARY PIVOT TABLE
# ==============================================================================

def build_device_pivot(df: pd.DataFrame) -> pd.DataFrame:

    pivot = pd.pivot_table(
        df,
        index="operating_mode",
        columns="status",
        values="temperature",
        aggfunc="mean",
        fill_value=0.0
    )

    pivot = pivot.round(2)

    return pivot