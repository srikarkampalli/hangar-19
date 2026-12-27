# Import libraries for getting secrets
import os, re, json
from dotenv import load_dotenv
import requests

# Import pandas for data sending
import pandas as pd

# Load environment variables
load_dotenv()
ESP_IP = os.getenv("ESP_IP")

# Print for good measure
print(ESP_IP)


def send_and_receive(input):
    if hasattr(input, "tolist"):
        input = input.tolist()

    # Send an array to the ESP32
    response = requests.post(f"http://{ESP_IP}/array", json={"data": input})
    print(f"POST RESPONSE: {response.json()}")

    # Receive the output from the ESP
    response = requests.get(f"http://{ESP_IP}/array", json={"data": input})
    received_array = response.json()["data"]
    print(f"Obtained array: {received_array}")

    # Return the output
    return received_array


def parse_matrix(raw_str):
    # Add commas between numbers (nobody understands regex)
    cleaned = re.sub(r"(?<=[0-9.])\s+(?=[0-9.-])", ", ", raw_str.strip())
    # Add commas between closing and opening brackets
    cleaned = re.sub(r"\]\s*\[", "], [", cleaned)
    return json.loads(cleaned)


def main():
    ml_df = pd.read_csv("data/ml_data.csv")

    raw_outputs = []

    # Send and receive the data from the ESP32
    for input_matrix in ml_df["input"]:
        # Parse the matrix
        parsed_matrix = parse_matrix(input_matrix)
        output = send_and_receive(parsed_matrix)
        raw_outputs.append(output)

    ml_df["hidden_output"] = raw_outputs

    # Remove the annoying unnamed columns
    ml_df = ml_df.loc[:, ~ml_df.columns.str.contains("Unnamed")]

    ml_df.to_csv("data/ml_data.csv")


if __name__ == "__main__":
    main()
