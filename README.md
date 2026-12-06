# EMD Signal Explorer

A Streamlit app for exploring uniformly sampled waveforms with Empirical Mode
Decomposition (EMD) and the Fast Fourier Transform (FFT).

## Features

- Upload a CSV or MATLAB waveform, or try a built-in synthetic fault signal sampled at 2,000 Hz.
- View RMS, peak-to-peak amplitude, crest factor, and Pearson kurtosis.
- Inspect the intrinsic mode functions (IMFs) and EMD residue.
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

## Upload a waveform

Enter the original sampling rate in Hz. Each row is one equally spaced sample.
The selected waveform must contain at least four finite numeric samples.

**CSV** files need a header. For example, save the text below as `waveform.csv`,
select the `amplitude` column, and enter `1000` Hz as its sampling rate.

```csv
amplitude
0.0
0.7
1.0
0.7
0.0
-0.7
-1.0
-0.7
```

**MAT** files can contain a real numeric row vector, column vector, or
samples-by-channels matrix. For a matrix, select the channel by its zero-based
column index. For MATLAB v7.3 files, resave as v7 or export to CSV.

## CSV output

The export includes `time_s`, `signal`, one `imf_N` column per extracted IMF,
and `residue`. The **Max IMF plots** control limits the number of plots.
The export always includes every extracted IMF.