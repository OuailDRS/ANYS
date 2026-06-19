// Annys - Chat Hook (PoC: no auth)
import { useState, useCallback } from "react";
import type { ChatMessage } from "../types";
import { sendTextMessage, sendVoiceMessage, newSession } from "../services/api";

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const addMessage = useCallback((text: string, isUser: boolean, emotion?: string) => {
    const msg: ChatMessage = { id: (isUser ? "u-" : "b-") + Date.now(), text, isUser, emotion, timestamp: new Date() };
    setMessages(prev => [...prev, msg]);
  }, []);

  const sendText = useCallback(async (text: string) => {
    if (!text.trim() || loading) return;
    setLoading(true); setError(null);
    addMessage(text, true);
    try {
      const response = await sendTextMessage(text);
      addMessage(response.assistant_text, false, response.emotion_detected);
      return response;
    } catch (err) {
      addMessage("[Erreur] Probleme de connexion au serveur.", false);
      setError(String(err));
    } finally { setLoading(false); }
  }, [loading, addMessage]);

  const sendVoice = useCallback(async (audioBlob: Blob) => {
    if (loading) return;
    setLoading(true); setError(null);
    addMessage("[Message vocal...]", true);
    try {
      const response = await sendVoiceMessage(audioBlob);
      setMessages(prev => {
        const updated = [...prev];
        const lastIdx = updated.length - 1;
        if (lastIdx >= 0 && updated[lastIdx].text === "[Message vocal...]") {
          updated[lastIdx] = { ...updated[lastIdx], text: response.patient_text };
        }
        return updated;
      });
      addMessage(response.assistant_text, false, response.emotion_detected);
      return response;
    } catch (err) {
      addMessage("[Erreur] Probleme lors du traitement vocal.", false);
      setError(String(err));
    } finally { setLoading(false); }
  }, [loading, addMessage]);

  const clearChat = useCallback(async () => {
    setMessages([]);
    setError(null);
    try { await newSession(); } catch {}
  }, []);

  return { messages, loading, error, sendText, sendVoice, clearChat };
}
