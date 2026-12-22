# Import all important modules
import unittest
from read_muse import read_muse_data


class EEGDataExists(unittest.TestCase):
    def setUp(self):
        self.eeg_df = read_muse_data(10)

    def test_is_nonzero(self):
        self.assertFalse(self.eeg_df.empty, "EEG DataFrame is empty")
        has_nonzero = (self.eeg_df != 0).any(axis=None)
        self.assertTrue(has_nonzero, "All EEG readings are zero")


if __name__ == "__main__":
    unittest.main()
