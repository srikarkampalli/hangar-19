# Import previous functions from modules
from read_muse import read_muse_data
from band_power import give_power_bands
from filter import ButterworthLowPass, ButterworthHighPass, NotchFilter
import pandas as pd
import numpy as np
import os


# Define the full function for the workflow
def run_collection_workflow(seconds, low_filter, high_filter, notch_filter):
    # Get the initial Muse data
    eeg_data = read_muse_data(seconds)
    if os.path.exists("eeg_data.csv"):
        os.remove("eeg_data.csv")

    # Create another DataFrame for processed data
    eeg_df = pd.DataFrame()
    channels = ["TP9", "AF7", "AF8", "TP10"]
    for channel in channels:
        y = []
        for sample in eeg_data[channel]:
            # Send each sample through the filters
            filtered = high_filter.process(sample)
            filtered = low_filter.process(filtered)
            filtered = notch_filter.process(filtered)
            y.append(filtered)

        y = np.array(y)

        # Create the new columns in the new DataFrame.
        eeg_df[channel] = y

        high_filter.reset()
        low_filter.reset()
        notch_filter.reset()

    power_dict = give_power_bands(eeg_df)

    # Transfer the relative power levels to a matrix
    bands = ["delta", "theta", "alpha", "beta", "gamma"]
    input_matrix = np.array(
        [[power_dict[ch][band]["rel"] for band in bands] for ch in channels]
    )

    # Find the average power and create the output
    avg_power = np.mean(input_matrix, axis=0)
    max_idx = np.argmax(avg_power)

    # Create the one-hot vector
    output_vector = np.zeros(len(avg_power), dtype=int)
    output_vector[max_idx] = 1

    return input_matrix, output_vector


# For testing purposes, obviously...
def main():
    # Create an appropriate filter.
    fs = 256
    low_filter = ButterworthLowPass(40, fs)
    high_filter = ButterworthHighPass(1, fs)
    notch_filter = NotchFilter(60, fs, 30)

    input_matrix_list = []
    output_vector_list = []

    # Create one hundred runs. Yes, I am serious.
    for _ in range(100):
        input_matrix, output_vector = run_collection_workflow(
            10, low_filter, high_filter, notch_filter
        )
        input_matrix_list.append(input_matrix)
        output_vector_list.append(output_vector)

    # Create DF and export
    data_df = pd.DataFrame()
    data_df["input"] = pd.Series(input_matrix_list)
    data_df["output"] = pd.Series(output_vector_list)
    data_df.to_csv("ml_data.csv")


# Run the main function only if I am running it in this file. We don't want any more issues.
if __name__ == "__main__":
    main()
