// Annys - Audio Recorder Component
import React from "react";
import { useAudioRecorder } from "../hooks/useAudioRecorder";

interface Props {
  onAudioReady: (blob: Blob) => void;
  disabled?: boolean;
}

export default function AudioRecorder({ onAudioReady, disabled }: Props) {
  const { isRecording, duration, startRecording, stopRecording } = useAudioRecorder();

  const handleClick = async () => {
    if (isRecording) {
      const blob = await stopRecording();
      if (blob.size > 0) onAudioReady(blob);
    } else {
      await startRecording();
    }
  };

  const formatTime = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return m + ":" + (s < 10 ? "0" : "") + s;
  };

  return (
    <button
      onClick={handleClick}
      disabled={disabled}
      className={"audio-recorder-btn " + (isRecording ? "recording" : "")}
      title={isRecording ? "Arrêter" : "Enregistrer"}
    >
      {isRecording ? formatTime(duration) : "MIC"}
    </button>
  );
}
