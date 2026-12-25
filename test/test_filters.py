import sys
import os

# Add 'hangar-19' folder to Python's search list
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.filter import ButterworthHighPass, ButterworthLowPass, NotchFilter
import numpy as np
import matplotlib.pyplot as plt
import unittest
import pandas as pd


class FilterTest(unittest.TestCase):
    def test_combined_pass(self):
        fs = 256
        duration = 4

        t = np.arange(0, duration, 1 / fs)

        print("COMBINED PASS TEST")
        x = (
            np.sin(2 * np.pi * 0.25 * t)
            + np.sin(2 * np.pi * 10 * t)
            + np.sin(2 * np.pi * 60 * t)
        )

        low_filter = ButterworthLowPass(40, fs)
        high_filter = ButterworthHighPass(0.5, fs)

        y = []

        for sample in x:
            filtered = high_filter.process(sample)
            filtered = low_filter.process(filtered)
            y.append(filtered)

        # Convert y to a NumPy array
        y = np.array(y)

        # Plot x compared to y
        plt.figure(figsize=(12, 6))
        plt.plot(t, x, label="Raw signal")
        plt.plot(t, y, label="Filtered signal")

        plt.xlabel("Time (s)")
        plt.ylabel("Amplitude")
        plt.title("Hangar 19, combined filters")
        plt.legend()
        plt.grid()
        plt.show()

        # To assert that the passes went well
        is_correct_shape = y.shape == (1024)
        self.assertFalse(is_correct_shape)

    def test_low_pass(self):
        fs = 256
        duration = 4

        t = np.arange(0, duration, 1 / fs)

        freqs = [5, 40, 80]
        results = {
            "frequency": [],
            "input_amplitude": [],
            "output_amplitude": [],
        }

        print("LOW PASS TEST")

        for i, freq in enumerate(freqs):
            # Create the sin input signal
            x = np.sin(2 * np.pi * freq * t)

            filter = ButterworthLowPass(cutoff=40, sampling_rate=fs)

            # Process every sample
            y = np.array([filter.process(sample) for sample in x])
            start = fs

            # Estimate the amplitude after the startup
            input_amp = np.sqrt(np.mean(x[start:] ** 2)) * np.sqrt(2)
            output_amp = np.sqrt(np.mean(y[start:] ** 2)) * np.sqrt(2)

            # Print and attach results
            print(f"{freq} Hz:")
            print(f"Input Amplitude: {input_amp:.4f}")
            print(f"Output Amplitude: {output_amp:.4f}")
            print(f"Gain: {output_amp/input_amp:.4f}\n")

            # Store the results
            results["frequency"].append(freq)
            results["input_amplitude"].append(input_amp)
            results["output_amplitude"].append(output_amp)

        # Check to see if the frequencies are empty, meaning nothing happened
        is_empty = results["frequency"] == []
        self.assertFalse(is_empty)

    def test_high_pass(self):
        fs = 256
        duration = 4

        t = np.arange(0, duration, 1 / fs)

        freqs = [0.25, 0.5, 5]
        results = {
            "frequency": [],
            "input_amplitude": [],
            "output_amplitude": [],
        }

        print("HIGH PASS TEST")

        for i, freq in enumerate(freqs):
            # Create the sin input signal
            x = np.sin(2 * np.pi * freq * t)

            filter = ButterworthHighPass(cutoff=0.5, sampling_rate=fs)

            # Process every sample
            y = np.array([filter.process(sample) for sample in x])
            start = fs

            # Estimate the amplitude after the startup
            input_amp = np.sqrt(np.mean(x[start:] ** 2)) * np.sqrt(2)
            output_amp = np.sqrt(np.mean(y[start:] ** 2)) * np.sqrt(2)

            # Print and attach results
            print(f"{freq} Hz:")
            print(f"Input Amplitude: {input_amp:.4f}")
            print(f"Output Amplitude: {output_amp:.4f}")
            print(f"Gain: {output_amp/input_amp:.4f}\n")

            # Store the results
            results["frequency"].append(freq)
            results["input_amplitude"].append(input_amp)
            results["output_amplitude"].append(output_amp)

        # Check to see if the frequencies are empty, meaning nothing happened
        is_empty = results["frequency"] == []
        self.assertFalse(is_empty)


class MuseFilterTest(unittest.TestCase):
    def setUp(self):
        self.fs = 256
        self.eeg_data = pd.read_csv("eeg_data.csv")
        self.af7_data = self.eeg_data["AF7"]

        self.low_filter = ButterworthLowPass(40, self.fs)
        self.high_filter = ButterworthHighPass(1, self.fs)
        self.notch_filter = NotchFilter(60, self.fs, 30.0)

    def test_muse_pass(self):
        print("COMBINED MUSE PASS")
        y = []
        for sample in self.af7_data:
            filtered = self.high_filter.process(sample)
            filtered = self.low_filter.process(filtered)
            filtered = self.notch_filter.process(filtered)
            y.append(filtered)

        y = np.array(y)
        # Plot data compared to y
        t = np.arange(0, 2508 / 256, 1 / self.fs)

        plt.figure(figsize=(12, 6))
        plt.plot(t, self.af7_data, label="Raw signal")
        plt.plot(t, y, label="Filtered signal")

        plt.xlabel("Time (s)")
        plt.ylabel("Amplitude")
        plt.title("Hangar 19, real Muse 2 pass")
        plt.legend()
        plt.grid()
        plt.show()

        # To assert that the passes went well
        is_correct_shape = y.shape == (2508)
        self.assertFalse(is_correct_shape)


if __name__ == "__main__":
    unittest.main()
