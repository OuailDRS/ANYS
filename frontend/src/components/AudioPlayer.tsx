// Annys - Audio Player Component
import React, { useEffect, useRef } from "react";

interface Props {
  audioBase64: string | null;
  autoPlay?: boolean;
}

export default function AudioPlayer({ audioBase64, autoPlay = true }: Props) {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [playing, setPlaying] = React.useState(false);

  useEffect(() => {
    if (audioBase64 && autoPlay) {
      playAudio(audioBase64);
    }
  }, [audioBase64]);

  const playAudio = (b64: string) => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current = null;
    }
    const audio = new Audio("data:audio/wav;base64," + b64);
    audio.onended = () => setPlaying(false);
    audio.onplay = () => setPlaying(true);
    audio.play().catch(console.error);
    audioRef.current = audio;
  };

  const handleReplay = () => {
    if (audioBase64) playAudio(audioBase64);
  };

  if (!audioBase64) return null;

  return (
    <button onClick={handleReplay} disabled={playing} className="audio-player-btn">
      {playing ? "Lecture..." : "Rejouer"}
    </button>
  );
}
