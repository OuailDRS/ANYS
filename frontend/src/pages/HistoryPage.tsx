// Annys - History Page
import React, { useEffect, useState } from "react";
import { getHistory } from "../services/api";
import type { Session } from "../types";

export default function HistoryPage() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState<string | null>(null);

  useEffect(() => {
    getHistory().then((res) => setSessions(res.sessions || [])).catch(console.error).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Chargement...</div>;

  return (
    <div className="history-container">
      <h1>Historique des sessions</h1>
      {sessions.length === 0 && <p>Aucune session trouvee.</p>}
      {sessions.map((session) => (
        <div key={session.id} className="session-card" onClick={() => setExpanded(expanded === session.id ? null : session.id)}>
          <div className="session-header">
            <span>Session du {session.started_at ? new Date(session.started_at).toLocaleDateString() : "?"}</span>
            <span>{session.message_count} messages</span>
          </div>
          {session.summary && <p className="session-summary">{session.summary}</p>}
          {expanded === session.id && session.messages && (
            <div className="session-messages">
              {session.messages.map((msg) => (
                <div key={msg.id} className={"history-msg " + msg.role}>
                  <strong>{msg.role === "patient" ? "Moi" : "Annys"}:</strong> {msg.content}
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
