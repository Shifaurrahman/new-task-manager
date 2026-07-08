import { useState, useEffect, useCallback } from "react";
import { sendMessage, getHistory } from "../api/chat";

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    getHistory()
      .then((history) => setMessages(history))
      .catch(() => setError("Could not load chat history."));
  }, []);

  const send = useCallback(async (text) => {
    if (!text.trim()) return;

    const userMessage = { role: "user", content: text, message_type: null, created_at: new Date().toISOString() };
    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);
    setError(null);

    try {
      const response = await sendMessage(text);
      setMessages((prev) => [
        ...prev,
        {
          role: response.role,
          content: response.content,
          message_type: response.message_type,
          category: response.category,
          topic: response.topic,
          notes_used: response.notes_used,
          created_at: new Date().toISOString(),
        },
      ]);
    } catch (err) {
      setError("Something went wrong. Check if the backend is running.");
    } finally {
      setLoading(false);
    }
  }, []);

  return { messages, send, loading, error };
}