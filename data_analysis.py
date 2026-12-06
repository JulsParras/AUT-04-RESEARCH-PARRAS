
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import skew

import pandas as pd

def load_data(file_path):
    try:
        df = pd.read_csv(file_path, header=None)

        df.columns = [
            "center", "left", "right",
            "steering", "throttle", "brake", "speed"
        ]

        print("Dataset loaded successfully!")
        print("Rows and columns:", df.shape)

        return df

    except FileNotFoundError:
        print("Error: Dataset file not found.")
        return None

    except Exception as e:
        print("Error loading dataset:", e)
        return None

def clean_data(df):
    try:
        rows_before = len(df)

        # Check invalid values
        negative_speed = df[df["speed"] < 0]
        invalid_steering = df[
            (df["steering"] < -1) |
            (df["steering"] > 1)
        ]

        # Remove duplicates
        cleaned_df = df.drop_duplicates().copy()

        # Calculate IQR outliers
        outlier_counts = {}

        for column in ["steering", "speed"]:
            q1 = cleaned_df[column].quantile(0.25)
            q3 = cleaned_df[column].quantile(0.75)
            iqr = q3 - q1

            lower = q1 - (1.5 * iqr)
            upper = q3 + (1.5 * iqr)

            outlier_counts[column] = (
                (cleaned_df[column] < lower) |
                (cleaned_df[column] > upper)
            ).sum()

        rows_after = len(cleaned_df)

        print("Negative speed:", len(negative_speed))
        print("Invalid steering:", len(invalid_steering))
        print("Outliers:", outlier_counts)
        print("Rows before:", rows_before)
        print("Rows after:", rows_after)
        print("Rows removed:", rows_before - rows_after)

        return cleaned_df

    except Exception as e:
        print("Error cleaning dataset:", e)
        return None