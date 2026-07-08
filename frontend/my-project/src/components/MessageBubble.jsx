const categoryColor = {
    work: "bg-work/15 text-work border-work/30",
    personal: "bg-personal/15 text-personal border-personal/30",
    general: "bg-muted/15 text-muted border-muted/30",
  };
  
  export default function MessageBubble({ message }) {
    const isUser = message.role === "user";
  
    return (
      <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
        <div
          className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
            isUser
              ? "bg-accent text-white rounded-br-sm"
              : "bg-surface text-gray-200 border border-border rounded-bl-sm"
          }`}
        >
          {message.message_type === "note" && (
            <span
              className={`inline-block mb-2 text-xs font-mono px-2 py-0.5 rounded-full border ${categoryColor[message.category] || categoryColor.general}`}
            >
              saved · {message.category}{message.topic ? ` · ${message.topic}` : ""}
            </span>
          )}
  
          <p className="whitespace-pre-wrap">{message.content}</p>
  
          {message.notes_used?.length > 0 && (
            <div className="mt-3 pt-2 border-t border-border/60 text-xs text-muted font-mono">
              based on {message.notes_used.length} saved note{message.notes_used.length > 1 ? "s" : ""}
            </div>
          )}
        </div>
      </div>
    );
  }