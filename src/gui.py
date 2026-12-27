# Import everything needed from the other modules
from filter import ButterworthHighPass, ButterworthLowPass, NotchFilter
from esp_send_data import parse_matrix, send_and_receive
from data_collection import run_collection_workflow
from train_model import hangar_19_cnn

# Get the other libraries in here too
import torch
import numpy as np
import customtkinter as ctk

# Create the model and put in original values
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = hangar_19_cnn().to(device)
state_dict = torch.load("data/model_weights.pth")
model.load_state_dict(state_dict)


# Make a basic function for running the full workflow and getting the output
def on_click(seconds):
    label_one.configure(text="Output coming!")
    fs = 256
    low_filter = ButterworthLowPass(40, fs)
    high_filter = ButterworthHighPass(1, fs)
    notch_filter = NotchFilter(60, fs, 30.0)
    input_matrix, _ = run_collection_workflow(
        seconds, low_filter, high_filter, notch_filter
    )

    received_data = send_and_receive(input_matrix)
    model_input = np.asarray(input_matrix, dtype=np.float32)

    y_hat = 0

    x = torch.from_numpy(model_input).unsqueeze(0).to(device)
    model.eval()
    with torch.no_grad():
        y_hat = model(x).flatten()

    output = []
    maximum = y_hat.max()
    for el in y_hat:
        if el == maximum:
            output.append(1)
        else:
            output.append(0)
    band_names = ["Delta", "Theta", "Alpha", "Beta", "Gamma"]

    # Make the proper label
    max_index = int(np.argmax(received_data))
    label_two.configure(text=f"Output: {band_names[max_index]}")


# Make the app
app = ctk.CTk()
app.geometry("1200x800+600+600")
app.title("Hangar 19 GUI")

# Create the button
button = ctk.CTkButton(master=app, text="Run (10s)", command=lambda: on_click(10))
button.pack(pady=(25, 10))

# First label underneath
label_one = ctk.CTkLabel(master=app, text="Waiting...")
label_one.pack(pady=5)

# Second label under the first
label_two = ctk.CTkLabel(master=app, text="Second Label")
label_two.pack(pady=5)

# Let it ride
app.mainloop()
