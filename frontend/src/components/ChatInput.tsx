// Annys - Chat Input Component
import React, { useState, useRef } from "react";
import AudioRecorder from "./AudioRecorder";

interface Props {
  onSendText: (text: string) => void;
  onSendVoice: (blob: Blob) => void;
  loading: boolean;
}

export default function ChatInput({ onSendText, onSendVoice, loading }: Props) {
  const [text, setText] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = (e?: React.FormEvent) => {
    e?.preventDefault();
    const trimmed = text.trim();
    if (trimmed && !loading) {
      onSendText(trimmed);
      setText("");
      if (textareaRef.current) textareaRef.current.style.height = "auto";
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleInput = () => {
    const el = textareaRef.current;
    if (el) {
      el.style.height = "auto";
      el.style.height = Math.min(el.scrollHeight, 120) + "px";
    }
  };

  const handleAudioReady = (blob: Blob) => {
    onSendVoice(blob);
  };

  return (
    <form onSubmit={handleSubmit} className="input-area">
      <textarea
        ref={textareaRef}
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        onInput={handleInput}
        placeholder="Ecrivez votre message ici..."
        rows={1}
        disabled={loading}
        className="chat-textarea"
      />
      <button
        type="submit"
        disabled={!text.trim() || loading}
        className="send-btn"
      >
        Envoyer
      </button>
      <AudioRecorder onAudioReady={handleAudioReady} disabled={loading} />
    </form>
  );
}
