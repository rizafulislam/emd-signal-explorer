import subprocess
import sys
from io import BytesIO
from pathlib import Path
from zlib import error as ZlibError

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from PyEMD import EMD
from scipy.io import loadmat
from scipy.io.matlab import MatReadError
from scipy.stats import kurtosis
from streamlit.runtime.scriptrunner import get_script_run_ctx

DEMO_FS = 2000.0
MIN_SAMPLES = 4


def generate_demo(duration):
    t = np.arange(round(DEMO_FS * duration)) / DEMO_FS
    fundamental = np.sin(2 * np.pi * 50 * t)
    harmonic = 0.35 * np.sin(2 * np.pi * 150 * t)
    burst = 0.8 * np.exp(-((t - 0.5) / 0.03) ** 2) * np.sin(2 * np.pi * 420 * t)
    noise = 0.08 * np.random.default_rng(42).normal(size=t.size)
    return fundamental + harmonic + burst + noise


def load_waveform(uploaded):
    data = BytesIO(uploaded.getvalue())
    if Path(uploaded.name).suffix.lower() == ".csv":
        try:
            frame = pd.read_csv(data, skip_blank_lines=False)
        except ValueError as exc:
            raise ValueError("Could not read the CSV. Use a comma-separated file with a header.") from exc
        if not isinstance(frame.index, pd.RangeIndex):
            raise ValueError("CSV rows must match the number of columns in the header.")
        column = st.selectbox("Signal column", frame.columns.tolist())
        return pd.to_numeric(frame[column], errors="coerce").to_numpy(dtype=float)

    try:
        variables = loadmat(data)
    except NotImplementedError as exc:
        raise ValueError("MATLAB v7.3 files are unsupported. Save as v7 or export to CSV.") from exc
    except (MatReadError, ValueError, OSError, IndexError, ZlibError) as exc:
        raise ValueError("Could not read the MAT file. Check that it is a valid MATLAB file.") from exc

    candidates = {}
    for name, value in variables.items():
        if name.startswith("__") or not isinstance(value, np.ndarray):
            continue
        array = np.squeeze(value)
        if array.dtype.kind in "iuf" and array.ndim in (1, 2) and array.size:
            candidates[name] = array

    if not candidates:
        raise ValueError("The MAT file must contain a real numeric vector or a 2-D samples-by-channels matrix.")

    name = st.selectbox("MAT variable", list(candidates))
    signal = candidates[name]
    if signal.ndim == 2:
        channel = st.number_input("Channel index", min_value=0, max_value=signal.shape[1] - 1, value=0)
        signal = signal[:, channel]
    return signal.astype(float)


def compute_fft(signal, fs):
    n = signal.size
    frequencies = np.fft.rfftfreq(n, d=1 / fs)
    magnitude = np.abs(np.fft.rfft(signal - signal.mean())) / n
    # Even lengths have an unpaired Nyquist bin. Odd lengths do not.
    if n % 2 == 0:
        magnitude[1:-1] *= 2
    else:
        magnitude[1:] *= 2
    return frequencies, magnitude


def signal_metrics(signal):
    rms = np.sqrt(np.mean(signal**2))
    peak = np.max(np.abs(signal))
    spread = np.ptp(signal)
    return {
        "RMS": f"{rms:.4f}",
        "Peak-to-Peak": f"{spread:.4f}",
        "Crest Factor": f"{peak / rms:.3f}" if rms > 0 else "N/A",
        "Kurtosis": f"{kurtosis(signal, fisher=False):.3f}" if spread > 0 else "N/A",
    }


def show_plot(horizontal, vertical, xlabel, ylabel, title):
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(horizontal, vertical, linewidth=1)
    ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
    ax.grid(alpha=0.3)
    st.pyplot(fig)
    plt.close(fig)


def main():
    st.set_page_config(page_title="EMD Signal Explorer", layout="wide")
    st.title("EMD Signal Explorer")
    st.caption("Explore waveforms, intrinsic mode functions (IMFs), and FFT spectra.")

    with st.sidebar:
        st.header("Signal input")
        source = st.radio("Source", ["Synthetic fault signal", "Upload CSV / MAT"])
        if source == "Synthetic fault signal":
            duration = st.slider("Duration (s)", 0.2, 5.0, 1.0, 0.2)
            fs = DEMO_FS
            st.caption(f"Sampling rate: {fs:,.0f} Hz")
            signal = generate_demo(duration)
        else:
            fs = st.number_input("Sampling rate (Hz)", min_value=0.001, value=2000.0, format="%.3f")
            uploaded = st.file_uploader("Choose a CSV or MAT file", type=["csv", "mat"])
            if uploaded is None:
                st.info("Upload a uniformly sampled waveform to begin.")
                st.stop()
            try:
                signal = load_waveform(uploaded)
            except ValueError as exc:
                st.error(str(exc))
                st.stop()
        max_imfs = st.slider("Max IMF plots", 1, 10, 6)

    if not np.isfinite(fs) or fs <= 0:
        st.error("Enter a finite sampling rate greater than zero.")
        st.stop()
    if signal.size < MIN_SAMPLES:
        st.error(f"The waveform must contain at least {MIN_SAMPLES} samples.")
        st.stop()
    if not np.isfinite(signal).all():
        st.error("The waveform contains missing, nonnumeric, or infinite samples. Fix them before uploading.")
        st.stop()

    t = np.arange(signal.size) / fs
    for column, (label, value) in zip(st.columns(4), signal_metrics(signal).items()):
        column.metric(label, value)

    emd = EMD()
    emd(signal)
    imfs, residue = emd.get_imfs_and_residue()
    components = {f"IMF {i}": imf for i, imf in enumerate(imfs, start=1)}
    wave_tab, imf_tab, fft_tab, export_tab = st.tabs(["Waveform", "IMFs", "FFT Spectrum", "Export"])

    with wave_tab:
        show_plot(t, signal, "Time (s)", "Amplitude", "Input waveform")

    with imf_tab:
        if not components:
            st.info("EMD extracted no IMFs from this waveform.")
        for label, imf in list(components.items())[:max_imfs]:
            show_plot(t, imf, "Time (s)", "Amplitude", label)
        show_plot(t, residue, "Time (s)", "Amplitude", "EMD residue")

    with fft_tab:
        signals = {"Original signal": signal, **components, "Residue": residue}
        selected = st.selectbox("Component to inspect", list(signals))
        frequencies, magnitude = compute_fft(signals[selected], fs)
        st.caption("One-sided amplitude spectrum with the mean removed.")
        show_plot(frequencies, magnitude, "Frequency (Hz)", "Amplitude", selected)

    with export_tab:
        columns = {"time_s": t, "signal": signal}
        columns.update({f"imf_{i}": imf for i, imf in enumerate(imfs, start=1)})
        columns["residue"] = residue
        export = pd.DataFrame(columns)
        st.download_button(
            "Download decomposition CSV",
            export.to_csv(index=False).encode("utf-8"),
            file_name="emd_decomposition.csv",
            mime="text/csv",
        )
        st.dataframe(export.head(20))


if __name__ == "__main__":
    if get_script_run_ctx(suppress_warning=True) is None:
        # Direct Python launch. Use the same interpreter to start Streamlit.
        command = [sys.executable, "-m", "streamlit", "run", str(Path(__file__).resolve())]
        try:
            raise SystemExit(subprocess.call(command))
        except KeyboardInterrupt:
            raise SystemExit(130) from None

    main()
