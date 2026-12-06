import unittest

import numpy as np
from PyEMD import EMD

from app import compute_fft, generate_demo


class SignalTests(unittest.TestCase):
    def test_fft_peak_frequency_and_amplitude(self):
        fs = 1000
        t = np.arange(fs) / fs
        signal = np.sin(2 * np.pi * 50 * t) + 0.4 * np.sin(2 * np.pi * 150 * t)
        frequencies, magnitude = compute_fft(signal, fs)

        self.assertEqual(frequencies[np.argmax(magnitude)], 50)
        np.testing.assert_allclose(magnitude[[50, 150]], [1.0, 0.4], atol=1e-12)

    def test_nyquist_amplitude(self):
        signal = (-1.0) ** np.arange(16)
        frequencies, magnitude = compute_fft(signal, 16)

        self.assertEqual(frequencies[-1], 8)
        self.assertAlmostEqual(magnitude[-1], 1.0)

    def test_imfs_and_residue_reconstruct_waveform(self):
        signal = generate_demo(1.0)
        emd = EMD()
        emd(signal)
        imfs, residue = emd.get_imfs_and_residue()

        self.assertGreater(len(imfs), 0)
        np.testing.assert_allclose(imfs.sum(axis=0) + residue, signal, atol=1e-10)