import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";

export default function ChatWindow({ messages, loading }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  if (messages.length === 0 && !loading) {
    return (
      <div className="flex-1 flex items-center justify-center text-muted text-sm">
        Send a quote to save it, or ask a question to get an answer.
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4">
      {messages.map((msg, idx) => (
        <MessageBubble key={idx} message={msg} />
      ))}

      {loading && (
        <div className="flex justify-start">
          <div className="bg-surface border border-border rounded-2xl rounded-bl-sm px-4 py-3 text-muted text-sm font-mono">
            thinking...
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}