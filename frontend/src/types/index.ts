// Annys types (PoC: no auth)
export interface ChatResponse {
  session_id: string;
  patient_text: string;
  assistant_text: string;
  emotion_detected?: string;
  urgency_detected?: boolean;
  language?: string;
}
export interface NewSessionResponse {
  session_id: string;
  message: string;
}
export interface Session {
  id: string; user_id: string; started_at: string | null;
  ended_at: string | null; summary: string | null;
  message_count: number; is_active: boolean; messages: Message[];
}
export interface Message {
  id: string; session_id: string;
  role: "patient" | "assistant" | "system";
  content: string; audio_path: string | null;
  emotion_detected: string | null; created_at: string | null;
}
export interface HistoryResponse {
  sessions: Session[];
}
export interface ChatMessage {
  id: string; text: string; isUser: boolean;
  emotion?: string; timestamp: Date;
}
