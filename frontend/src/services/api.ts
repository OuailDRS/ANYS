// Annys - API Service (PoC: no auth)
import axios from "axios";
import type { ChatResponse, HistoryResponse } from "../types";

const API_BASE = "/api";
const api = axios.create({
  baseURL: API_BASE,
  timeout: 60000,
  headers: { "Content-Type": "application/json" },
});

export async function sendTextMessage(text: string): Promise<ChatResponse> {
  const formData = new FormData();
  formData.append("text", text);
  const { data } = await api.post<ChatResponse>("/chat/text", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function sendVoiceMessage(audioBlob: Blob): Promise<ChatResponse> {
  const formData = new FormData();
  formData.append("audio", audioBlob, "recording.wav");
  const { data } = await api.post<ChatResponse>("/chat/voice", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function newSession(): Promise<{ session_id: string; message: string }> {
  const { data } = await api.post("/chat/new-session");
  return data;
}

export async function getHistory(): Promise<HistoryResponse> {
  const { data } = await api.get<HistoryResponse>("/memory/history");
  return data;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const { data } = await api.get("/health");
    return data.status === "healthy";
  } catch {
    return false;
  }
}

export default api;
