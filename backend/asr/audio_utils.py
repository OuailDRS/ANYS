"""
Audio utility functions for ASR pipeline.
"""
import io
import wave
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, Union

def read_audio(file_path: Union[str, Path]) -> Tuple[np.ndarray, int]:
    """Read audio file and return (audio_array, sample_rate)."""
    import soundfile as sf
    data, sr = sf.read(str(file_path))
    if len(data.shape) > 1:
        data = data.mean(axis=1)
    return data, sr

def write_audio(file_path: Union[str, Path], data: np.ndarray, sample_rate: int):
    """Write audio array to WAV file."""
    import soundfile as sf
    sf.write(str(file_path), data, sample_rate)

def resample_audio(data: np.ndarray, orig_sr: int, target_sr: int = 16000) -> np.ndarray:
    """Resample audio to target sample rate."""
    import librosa
    if orig_sr == target_sr:
        return data
    return librosa.resample(data, orig_sr=orig_sr, target_sr=target_sr, res_type="kaiser_best")

def normalize_audio(data: np.ndarray) -> np.ndarray:
    """Normalize audio to [-1, 1] range."""
    max_val = np.max(np.abs(data))
    if max_val > 0:
        return data / max_val
    return data

def convert_bytes_to_array(audio_bytes: bytes) -> Tuple[np.ndarray, int]:
    """Convert raw audio bytes to numpy array."""
    import soundfile as sf
    import io
    with io.BytesIO(audio_bytes) as buf:
        data, sr = sf.read(buf)
    if len(data.shape) > 1:
        data = data.mean(axis=1)
    return data, sr

def convert_array_to_bytes(data: np.ndarray, sample_rate: int, format: str = "WAV") -> bytes:
    """Convert numpy array to audio bytes."""
    import soundfile as sf
    import io
    with io.BytesIO() as buf:
        sf.write(buf, data, sample_rate, format=format)
        return buf.getvalue()

def save_temp_audio(audio_bytes: bytes, suffix: str = ".wav") -> str:
    """Save audio bytes to a temporary file and return the path."""
    import tempfile
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(audio_bytes)
        return tmp.name
