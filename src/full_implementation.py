# Import previous functions from modules
from read_muse import read_muse_data
from band_power import give_power_bands
from filter import ButterworthLowPass, ButterworthHighPass, NotchFilter
import pandas as pd
import numpy as np


def run_full_workflow(seconds, low_filter, high_filter, notch_filter):
    # Get the initial Muse data
    eeg_data = read_muse_data(seconds)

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

    power_dict = give_power_bands(eeg_df)
    return power_dict


# For testing purposes, obviously...
if __name__ == "__main__":
    # Create an appropriate filter.
    fs = 256
    low_filter = ButterworthLowPass(40, fs)
    high_filter = ButterworthHighPass(1, fs)
    notch_filter = NotchFilter(60, fs, 30)
    power_dict = run_full_workflow(1, low_filter, high_filter, notch_filter)

    # Print the final power dictionary
    print(power_dict)
