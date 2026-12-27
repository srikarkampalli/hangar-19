# Import important modules

import numpy as np
from scipy import integrate, signal

# Import the bands and their respective frequencies
bands = {
    "delta": (1, 4),
    "theta": (4, 8),
    "alpha": (8, 13),
    "beta": (13, 30),
    "gamma": (30, 40),
}


# Create a function for getting the power of the bands
def give_power_bands(eeg_data, window_sec=2):
    # Yes, I am assuming that the EEG data comes in the beautiful form of a DataFrame.
    fs = 256
    number_per_seg = int(window_sec * fs)

    power_dict = dict()
    channels = ["TP9", "AF7", "AF8", "TP10"]

    # Cycle through the channels
    for channel in channels:
        channel_data = eeg_data[channel].to_numpy()

        # Get the Power Spectral Density with Welch's method
        freqs, psd = signal.welch(channel_data, fs=fs, nperseg=number_per_seg)

        # Obtain the frequency resolution
        freq_res = freqs[1] - freqs[0]

        # Get the total power
        total_power = integrate.simpson(psd, dx=freq_res)

        power_dict[channel] = dict()

        # Selectively integrate for each band and append to the dict
        for band_name, (low, high) in bands.items():
            idx_band = np.logical_and(freqs >= low, freqs <= high)
            abs_power = integrate.simpson(psd[idx_band], dx=freq_res)
            rel_power = abs_power / total_power

            power_dict[channel][band_name] = {
                "abs": abs_power,
                "rel": rel_power,
            }

    return power_dict
