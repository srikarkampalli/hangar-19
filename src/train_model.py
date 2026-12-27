# Get the basic modules in
import torch, ast, re, json
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader, random_split
import pandas as pd
import numpy as np


# Get the parsing in
def parse_matrix(raw_str):
    # Add commas between numbers (nobody understands regex)
    cleaned = re.sub(r"(?<=[0-9.])\s+(?=[0-9.-])", ", ", raw_str.strip())
    # Add commas between closing and opening brackets
    cleaned = re.sub(r"\]\s*\[", "], [", cleaned)
    return json.loads(cleaned)


class EEGDataset(Dataset):
    def __init__(self):
        df = pd.read_csv("data/ml_data.csv")

        X_list = [parse_matrix(row) for row in df.iloc[:, 1]]

        y_list = [parse_matrix(row) for row in df.iloc[:, 2]]

        # Create float32 tensors
        self.X = torch.tensor(np.array(X_list), dtype=torch.float32)
        self.y = torch.tensor(np.array(y_list), dtype=torch.float32)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, index):
        return self.X[index], self.y[index]


class hangar_19_cnn(nn.Module):
    def __init__(self):
        super().__init__()

        self.features = nn.Sequential(
            nn.Conv1d(
                in_channels=4,
                out_channels=16,
                kernel_size=5,
                padding=2,
            ),
            nn.ReLU(),
            nn.Conv1d(in_channels=16, out_channels=32, kernel_size=5, padding=2),
            nn.ReLU(),
        )

        self.pool = nn.AdaptiveAvgPool1d(1)

        self.classifier = nn.Linear(32, 5)

    def forward(self, x):
        x = self.features(x)
        x = self.pool(x)
        x = x.squeeze(-1)
        x = self.classifier(x)

        return x


if __name__ == "__main__":
    eeg_data = EEGDataset()
    generator = torch.Generator().manual_seed(42)
    train_ds, val_ds, test_ds = random_split(
        eeg_data, [0.7, 0.15, 0.15], generator=generator
    )

    # Create the final DataLoaders
    train_loader = DataLoader(train_ds, batch_size=5, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=3, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=3, shuffle=False)

    # Define the torch device and model
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = hangar_19_cnn().to(device)

    # Define the loss function and hyperparameters
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adadelta(model.parameters(), lr=1e-3)
    epochs = 20


# Set up the training function
def train(epochs):
    for epoch in range(1, epochs + 1):
        # Set the model in train mode
        model.train()
        train_loss = 0.0
        for X_batch, y_batch in train_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)

            # Do the usual of getting losses
            optimizer.zero_grad()
            y_hat = model(X_batch)
            loss = criterion(y_hat, y_batch)
            loss.backward()
            optimizer.step()

            train_loss += loss.item() * 5

        # Validation step
        val_loss = 0.0
        model.eval()
        with torch.no_grad():
            # Literally the same as train, just in eval mode
            for X_batch, y_batch in val_loader:
                X_batch, y_batch = X_batch.to(device), y_batch.to(device)
                y_hat = model(X_batch)
                loss = criterion(y_hat, y_batch)
                val_loss += loss.item() * 3

        # Print out the updated results
        train_loss /= 75
        val_loss /= 15
        print(
            f"Epoch {epoch:02d}, Train loss: {train_loss:.4f}, Val loss: {val_loss:.4f}"
        )


def evaluate():
    # Literally the same thing as val
    model.eval()
    eval_loss = 0.0
    with torch.no_grad():
        for X_batch, y_batch in val_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            y_hat = model(X_batch)
            loss = criterion(y_hat, y_batch)
            eval_loss += loss.item() * 3
    eval_loss /= 15
    print(f"Eval loss: {eval_loss:.4f}")

    train(20)
    evaluate()

    torch.save(model.state_dict(), "data/model_weights.pth")
