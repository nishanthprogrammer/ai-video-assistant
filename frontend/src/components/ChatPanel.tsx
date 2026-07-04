import { useState } from "react";
import type { FormEvent } from "react";

import type { ChatMessage } from "../types";
import { TimestampChip } from "./TimestampChip";

interface ChatPanelProps {
  messages: ChatMessage[];
  loading: boolean;
  onSend: (question: string) => void;
  onSeek: (seconds: number) => void;
  disabled?: boolean;
}

export function ChatPanel({
  messages,
  loading,
  onSend,
  onSeek,
  disabled,
}: ChatPanelProps) {
  const [question, setQuestion] = useState("");

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || loading || disabled) return;
    onSend(trimmed);
    setQuestion("");
  };

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <h2>Ask about this video</h2>
        <p>Get answers grounded in the transcript with clickable timestamps.</p>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <p className="chat-empty">
            Try: &quot;What is gradient descent?&quot; or &quot;Summarize the main idea.&quot;
          </p>
        )}

        {messages.map((message) => (
          <div key={message.id} className={`chat-message ${message.role}`}>
            <div className="chat-bubble">{message.content}</div>
            {message.role === "assistant" && message.sources && message.sources.length > 0 && (
              <div className="source-chips">
                {message.sources.map((source) => (
                  <TimestampChip
                    key={`${source.label}-${source.start_sec}`}
                    source={source}
                    onSeek={onSeek}
                  />
                ))}
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="chat-message assistant">
            <div className="chat-bubble loading-bubble">
              <span className="spinner" />
              Thinking...
            </div>
          </div>
        )}
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Ask a question about the video..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={disabled || loading}
          maxLength={500}
        />
        <button type="submit" disabled={disabled || loading || !question.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}
