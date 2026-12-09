# EMD Signal Explorer

[![Python tests](https://github.com/rizafulislam/emd-signal-explorer/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/rizafulislam/emd-signal-explorer/actions/workflows/tests.yml)

A Streamlit app for exploring uniformly sampled waveforms with Empirical Mode
Decomposition (EMD) and the Fast Fourier Transform (FFT).

![FFT spectrum with peaks at 50 Hz and 150 Hz](assets/fft-spectrum.webp)

## Features

- Upload a CSV or MATLAB waveform, or try the built-in synthetic fault signal sampled at 2,000 Hz.
- View RMS, peak-to-peak amplitude, crest factor, and Pearson kurtosis.
- Inspect intrinsic mode functions (IMFs) and the EMD residue.
- Plot one-sided FFT amplitude spectra with the mean removed.
- Export time, the original signal, all IMFs, and the residue to CSV.

## Run locally

Tested with Python 3.12. From the project folder, run:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open the local URL shown in the terminal. If Streamlit prompts for an email
on the first run, press Enter to skip it. Press Ctrl+C to stop the app.

## Try the example waveform

1. Download [`demo_waveform.csv`](examples/demo_waveform.csv).
2. Select **Upload CSV / MAT**, upload the file, and choose the `amplitude` column.
3. Set **Sampling rate (Hz)** to `1000`.
4. Open **FFT Spectrum** and select **Original signal**.

The screenshot above shows the expected peaks at **50 Hz** and **150 Hz**,
with amplitudes of **1.0** and **0.4**, respectively.

## Upload your own waveform

Enter the original sampling rate in Hz. The waveform must contain at least
four finite numeric samples at equally spaced time intervals.

- **CSV** files need a header. Select the column that contains the waveform.
- **MAT** files can contain a real numeric row vector, column vector, or
  samples-by-channels matrix. For a matrix, select the channel using its
  zero-based column index. For MATLAB v7.3 files, resave as v7 or export to CSV.

## CSV output

The export includes `time_s`, `signal`, one `imf_N` column per extracted IMF,
and `residue`. **Max IMF plots** controls how many IMFs appear in the plot
view. The CSV includes every extracted IMF.
[Open the live demo](https://emd-signal-explorer.streamlit.app/)
