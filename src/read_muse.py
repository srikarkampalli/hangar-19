# Import all important modules
import time
import pandas as pd
import matplotlib.pyplot as plt
from brainflow.board_shim import (
    BoardShim,
    BrainFlowInputParams,
    BoardIds,
    BrainFlowPresets,
)


def read_muse_data(seconds):
    # Enable dev logs for BLE connection loggging
    BoardShim.enable_dev_board_logger()

    params = BrainFlowInputParams()
    # params.serial_number = "Muse-XXXX"

    board_id = BoardIds.MUSE_2_BOARD.value
    board = BoardShim(board_id, params)

    # Attempt to stream data for ten seconds
    try:
        board.prepare_session()

        # Set the headset to give four EEG channels, PPG, and IMU data
        board.config_board("p51")

        board.start_stream()
        print(f"Streaming data for only {seconds} seconds")
        time.sleep(seconds)

        # Get all buffered data and clear the internal buffer
        eeg_data = board.get_board_data(preset=BrainFlowPresets.DEFAULT_PRESET)
        imu_data = board.get_board_data(preset=BrainFlowPresets.AUXILIARY_PRESET)
        ppg_data = board.get_board_data(preset=BrainFlowPresets.ANCILLARY_PRESET)
    except Exception as e:
        print("Exception", str(e))
    finally:
        # Stop the session
        if board.is_prepared():
            board.stop_stream()
            board.release_session()

    # Get EEG and timestamp channel
    eeg_channels = BoardShim.get_eeg_channels(board_id)
    ts_channel = BoardShim.get_timestamp_channel(board_id)

    # Get the columns and set the timestamp index
    eeg_df = pd.DataFrame(
        eeg_data[eeg_channels].T, columns=["TP9", "AF7", "AF8", "TP10"]
    )
    eeg_df["Timestamp"] = eeg_data[ts_channel]
    eeg_df["Timestamp"] = eeg_df["Timestamp"] - (eeg_df["Timestamp"]).min()

    # Add IMU DataFrame

    imu_channels = (
        BoardShim.get_accel_channels(board_id, BrainFlowPresets.AUXILIARY_PRESET)
        + BoardShim.get_gyro_channels(board_id, BrainFlowPresets.AUXILIARY_PRESET),
    )

    imu_ts = BoardShim.get_timestamp_channel(
        board_id, BrainFlowPresets.AUXILIARY_PRESET
    )
    imu_df = pd.DataFrame(
        imu_data[imu_channels].T,
        columns=["Accel_X", "Accel_Y", "Accel_Z", "Gyro_X", "Gyro_Y", "Gyro_Z"],
    )
    imu_df["Timestamp"] = imu_data[imu_ts]
    imu_df["Timestamp"] = imu_df["Timestamp"] - imu_df["Timestamp"].min()

    # Add PPG dataframe

    ppg_channels = BoardShim.get_ppg_channels(
        board_id, BrainFlowPresets.ANCILLARY_PRESET
    )
    ppg_ts = BoardShim.get_timestamp_channel(
        board_id, BrainFlowPresets.ANCILLARY_PRESET
    )
    ppg_df = pd.DataFrame(
        ppg_data[ppg_channels].T, columns=["PPG_Ambient", "PPG_IR", "PPG_Red"]
    )
    ppg_df["Timestamp"] = ppg_data[ppg_ts]
    ppg_df["Timestamp"] = ppg_df["Timestamp"] - ppg_df["Timestamp"].min()

    # Align all of the DataFrames
    eeg_df = pd.merge_asof(
        eeg_df.sort_values("Timestamp"),
        imu_df.sort_values("Timestamp"),
        on="Timestamp",
        direction="nearest",
    )

    eeg_df = pd.merge_asof(
        eeg_df,
        ppg_df.sort_values("Timestamp"),
        on="Timestamp",
        direction="nearest",
    )

    eeg_df = eeg_df.set_index("Timestamp")

    # Plot the raw signals (processing will be later)
    eeg_df.plot(y=["TP9", "AF7", "AF8", "TP10"], kind="line")

    plt.title("Raw EEG Data from Muse 2")
    plt.ylabel("Microvolts")
    plt.show()

    # Return a CSV
    eeg_df.to_csv("eeg_data.csv")

    # Return the dataframe
    return eeg_df
