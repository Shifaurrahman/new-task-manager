import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const client = axios.create({ baseURL: API_BASE_URL });

export async function sendMessage(message) {
  const { data } = await client.post("/chat/message", { message });
  return data;
}

export async function getHistory() {
  const { data } = await client.get("/chat/history");
  return data;
}