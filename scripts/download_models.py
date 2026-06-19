"""
Download Hugging Face models for Annys.
Usage: python scripts/download_models.py [--asr] [--summarizer] [--tts] [--all]
"""
import os
import sys
import argparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("download_models")


def download_asr():
    """Download ASR model."""
    model = os.getenv("ASR_MODEL_NAME", "nvidia/nemotron-3.5-asr-streaming-0.6b")
    logger.info(f"Downloading ASR model: {model}")
    from transformers import pipeline
    pipe = pipeline("automatic-speech-recognition", model=model)
    logger.info(f"ASR model downloaded: {model}")
    return True


def download_summarizer():
    """Download summarization model."""
    model = os.getenv("SUMMARIZER_MODEL_NAME", "facebook/bart-large-cnn")
    logger.info(f"Downloading summarizer: {model}")
    from transformers import pipeline
    pipe = pipeline("summarization", model=model)
    logger.info(f"Summarizer downloaded: {model}")
    return True


def download_tts():
    """Download TTS model."""
    model = os.getenv("TTS_MODEL_NAME", "suno/bark-small")
    logger.info(f"Downloading TTS model: {model}")
    from transformers import pipeline
    pipe = pipeline("text-to-speech", model=model)
    logger.info(f"TTS model downloaded: {model}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Download Annys HF models")
    parser.add_argument("--asr", action="store_true", help="Download ASR model")
    parser.add_argument("--summarizer", action="store_true", help="Download summarizer")
    parser.add_argument("--tts", action="store_true", help="Download TTS model")
    parser.add_argument("--all", action="store_true", help="Download all models")
    args = parser.parse_args()
    
    if args.all or not any([args.asr, args.summarizer, args.tts]):
        args.asr = args.summarizer = args.tts = True
    
    if args.asr:
        download_asr()
    if args.summarizer:
        download_summarizer()
    if args.tts:
        download_tts()
    
    logger.info("All models downloaded successfully!")


if __name__ == "__main__":
    main()
