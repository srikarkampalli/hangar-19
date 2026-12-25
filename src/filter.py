import math

# Create the low-pass filter


class ButterworthLowPass:
    def __init__(self, cutoff, sampling_rate):
        # Store the specifications in the self
        self.cutoff = cutoff
        self.sampling_rate = sampling_rate

        # Calculate the coefficients
        K = math.tan(math.pi * self.cutoff / self.sampling_rate)
        D = 1 + math.sqrt(2) * K + K**2

        self.a1 = (2 * (K**2 - 1)) / D
        self.a2 = (1 - math.sqrt(2) * K + K**2) / D

        self.b0 = K**2 / D
        self.b1 = (2 * K**2) / D
        self.b2 = K**2 / D

        # Store previous input and output samples
        self.x1 = 0.0
        self.x2 = 0.0

        self.y1 = 0.0
        self.y2 = 0.0

    def process(self, x):
        # Create the difference equation
        y = (
            self.b0 * x
            + self.b1 * self.x1
            + self.b2 * self.x2
            - self.a1 * self.y1
            - self.a2 * self.y2
        )

        # Update!
        self.x2 = self.x1
        self.x1 = x

        self.y2 = self.y1
        self.y1 = y

        return y

    def reset(self):
        self.x1 = 0.0
        self.x2 = 0.0
        self.y1 = 0.0
        self.y2 = 0.0


class ButterworthHighPass:
    def __init__(self, cutoff, sampling_rate):
        # Store the specifications in the self
        self.cutoff = cutoff
        self.sampling_rate = sampling_rate

        # Calculate the coefficients
        K = math.tan(math.pi * self.cutoff / self.sampling_rate)
        D = 1 + math.sqrt(2) * K + K**2

        self.a1 = (2 * (K**2 - 1)) / D
        self.a2 = (1 - math.sqrt(2) * K + K**2) / D

        self.b0 = 1 / D
        self.b1 = -2 / D
        self.b2 = 1 / D

        # Store previous input and output samples
        self.x1 = 0.0
        self.x2 = 0.0

        self.y1 = 0.0
        self.y2 = 0.0

    def process(self, x):
        # Create the difference equation
        y = (
            self.b0 * x
            + self.b1 * self.x1
            + self.b2 * self.x2
            - self.a1 * self.y1
            - self.a2 * self.y2
        )

        # Update!
        self.x2 = self.x1
        self.x1 = x

        self.y2 = self.y1
        self.y1 = y

        return y

    def reset(self):
        self.x1 = 0.0
        self.x2 = 0.0
        self.y1 = 0.0
        self.y2 = 0.0


class NotchFilter:
    def __init__(self, target_freq, sampling_rate, Q):
        # Store parameters in self
        self.target_freq = target_freq
        self.sampling_rate = sampling_rate
        self.Q = Q

        w0 = (2 * math.pi * target_freq) / (sampling_rate)
        alpha = math.sin(w0) / (2 * Q)

        # Create proper coefficients
        self.b0 = 1
        self.b1 = -2 * math.cos(w0)
        self.b2 = 1

        self.a0 = 1 + alpha
        self.a1 = -2 * math.cos(w0)
        self.a2 = 1 - alpha

        # Create previous inputs and outputs
        self.x1 = 0.0
        self.x2 = 0.0

        self.y1 = 0.0
        self.y2 = 0.0

    def process(self, x):
        y = (
            self.b0 * x
            + self.b1 * self.x1
            + self.b2 * self.x2
            - self.a1 * self.y1
            - self.a2 * self.y2
        )

        # Update!
        self.x2 = self.x1
        self.x1 = x

        self.y2 = self.y1
        self.y1 = y

        return y

    def reset(self):
        # Turn everything back...to the start.
        self.x1 = 0.0
        self.x2 = 0.0
        self.y1 = 0.0
        self.y2 = 0.0
