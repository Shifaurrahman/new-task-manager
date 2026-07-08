import { useState } from "react";
import { Send } from "lucide-react";

export default function MessageInput({ onSend, disabled }) {
  const [text, setText] = useState("");

  const handleSend = () => {
    onSend(text);
    setText("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="border-t border-border bg-surface px-4 py-3 flex items-end gap-2">
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Type a quote or ask a question..."
        rows={1}
        disabled={disabled}
        className="flex-1 resize-none bg-base border border-border rounded-xl px-3 py-2 text-sm text-gray-200 placeholder-muted focus:outline-none focus:ring-2 focus:ring-accent/50"
      />
      <button
        onClick={handleSend}
        disabled={disabled || !text.trim()}
        className="bg-accent text-white rounded-xl p-2.5 disabled:opacity-40 disabled:cursor-not-allowed hover:bg-accent/90 transition"
      >
        <Send size={18} />
      </button>
    </div>
  );
}