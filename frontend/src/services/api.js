/**
 * API service — all backend communication goes through here.
 */
import axios from "axios";

const api = axios.create({ baseURL: "/api" });

/* ── Chat ──────────────────────────────────────────────────────── */
export async function chat(question, nContext = 15) {
  const { data } = await api.post("/chat", { question, n_context: nContext });
  return data;
}

/* ── Health ────────────────────────────────────────────────────── */
export async function healthCheck() {
  const { data } = await api.get("/health");
  return data;
}

/* ── Sync ──────────────────────────────────────────────────────── */
export async function syncLocalFiles() {
  const { data } = await api.post("/sync");
  return data;
}
