// Annys - Message Bubble Component
import React from "react";
import type { ChatMessage } from "../types";

interface Props {
  message: ChatMessage;
}

export default function MessageBubble({ message }: Props) {
  return (
    <div className={"message-row " + (message.isUser ? "user" : "bot")}>
      <div className={"message-bubble " + (message.isUser ? "user-bubble" : "bot-bubble")}>
        <div className="message-text">{message.text}</div>
        {message.emotion && !message.isUser && (
          <div className="emotion-tag">{message.emotion}</div>
        )}
      </div>
    </div>
  );
}
