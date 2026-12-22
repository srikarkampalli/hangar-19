import sys
import os

# Add 'hangar-19' folder to Python's search list
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.band_power import give_power_bands
from src.filter import ButterworthHighPass, ButterworthLowPass
import numpy as np
import matplotlib.pyplot as plt
import unittest
import pandas as pd


class Power(unittest.TestCase):
    def setUp(self):
        self.fs = 256
        self.eeg_data = pd.read_csv("eeg_data.csv")
        self.low_filter = ButterworthLowPass(40, self.fs)
        self.high_filter = ButterworthHighPass(1, self.fs)

    def test_muse_pass(self):
        eeg_df = pd.DataFrame()

        channels = ["TP9", "AF7", "AF8", "TP10"]
        for channel in channels:
            y = []
            for sample in self.eeg_data[channel]:
                filtered = self.high_filter.process(sample)
                filtered = self.low_filter.process(filtered)
                y.append(filtered)

            y = np.array(y)
            # Plot data compared to y
            t = np.arange(0, 2508 / 256, 1 / self.fs)

            eeg_df[channel] = y

            self.high_filter.reset()
            self.low_filter.reset()

        power_dict = give_power_bands(eeg_df)
        print(power_dict)

        self.assertTrue(not eeg_df.empty)


if __name__ == "__main__":
    unittest.main()
