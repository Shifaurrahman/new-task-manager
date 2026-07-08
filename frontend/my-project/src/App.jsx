import { useChat } from "./hooks/useChat";
import ChatWindow from "./components/ChatWindow";
import MessageInput from "./components/MessageInput";

export default function App() {
  const { messages, send, loading, error } = useChat();

  return (
    <div className="h-screen flex flex-col bg-base font-sans">
      <header className="border-b border-border px-4 py-3">
        <h1 className="text-gray-200 font-semibold text-sm">Task Manager</h1>
        <p className="text-muted text-xs font-mono">quotes + questions, one place</p>
      </header>

      {error && (
        <div className="bg-red-500/10 text-red-400 text-xs font-mono px-4 py-2 border-b border-red-500/20">
          {error}
        </div>
      )}

      <ChatWindow messages={messages} loading={loading} />
      <MessageInput onSend={send} disabled={loading} />
    </div>
  );
}