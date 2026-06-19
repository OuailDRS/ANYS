// Annys - Main Chat Page
import React, { useEffect, useRef } from "react";
import { useChat } from "../hooks/useChat";
import MessageBubble from "../components/MessageBubble";
import ChatInput from "../components/ChatInput";
import AudioPlayer from "../components/AudioPlayer";
import { checkHealth } from "../services/api";
import "./ChatPage.css";

export default function ChatPage() {
  const { messages, loading, sessionId, error, sendText, sendVoice, clearChat } = useChat();
  const bottomRef = useRef<HTMLDivElement>(null);
  const [serverStatus, setServerStatus] = React.useState<boolean | null>(null);
  const [lastAudio, setLastAudio] = React.useState<string | null>(null);

  useEffect(() => { checkHealth().then(setServerStatus); }, []);
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const handleSendText = async (text: string) => {
    const response = await sendText(text);
    if (response?.audio_base64) setLastAudio(response.audio_base64);
  };

  const handleSendVoice = async (blob: Blob) => {
    const response = await sendVoice(blob);
    if (response?.audio_base64) setLastAudio(response.audio_base64);
  };

  return (
    <div className="chat-container">
      <header className="chat-header">
        <div className="header-left">
          <h1>Annys</h1>
          <span className={"status-dot " + (serverStatus === true ? "online" : serverStatus === false ? "offline" : "checking")} />
          <span className="status-text">
            {serverStatus === true ? "Connecte" : serverStatus === false ? "Serveur indisponible" : "Verification..."}
          </span>
        </div>
        <button onClick={clearChat} className="clear-btn">Nouveau</button>
      </header>
      <div className="messages-area">
        {messages.length === 0 && (
          <div className="empty-state">
            <h2>Bonjour, je suis Annys</h2>
            <p>Je suis votre assistant bien-etre. Parlez-moi de ce qui vous preoccupe, en francais ou en anglais.</p>
            <p className="hint">Appuyez sur le micro pour dicter, ou ecrivez ci-dessous.</p>
            {error && <div className="error-banner">{error}</div>}
          </div>
        )}
        {messages.map((m) => <MessageBubble key={m.id} message={m} />)}
        {loading && (
          <div className="message-row bot">
            <div className="message-bubble bot-bubble loading-dots">
              <span>.</span><span>.</span><span>.</span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      {lastAudio && <AudioPlayer audioBase64={lastAudio} />}
      <ChatInput onSendText={handleSendText} onSendVoice={handleSendVoice} loading={loading} />
    </div>
  );
}
