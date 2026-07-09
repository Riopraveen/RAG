import React, { useState, useRef, useEffect } from "react";
import { FiSend, FiTrash2 } from "react-icons/fi";
import { chat } from "../services/api";

/* ── Structured response parser ─────────────────────────────────── */
function parseStructuredResponse(text) {
  const sections = [];

  // Split text into Everything Before Metadata (Answer) and Metadata
  const parts = text.split(/📋(?:\s*\*?\*?METADATA\*?\*?)?|📋\s*Exact Policy Reference:/i);

  if (parts.length > 1) {
    let answerText = parts[0].trim();
    // Strip "✦ DIRECT ANSWER" or similar headers if LLM included them
    answerText = answerText.replace(/(?:✦\s*)?(?:\*?\*?DIRECT\s*ANSWER\*?\*?)[\s:]*/i, '').trim();

    if (answerText) {
      sections.push({
        key: "direct-answer",
        label: "Direct Answer",
        icon: "✦",
        body: answerText,
      });
    }

    sections.push({
      key: "metadata",
      label: "Source Metadata",
      icon: "📋",
      body: parts[1].trim(),
    });
  } else {
    // Fallback: if no 📋 is found, render the whole thing as an answer
    sections.push({ key: "answer", label: "Answer", icon: "✦", body: text.trim().replace(/(?:✦\s*)?(?:\*?\*?DIRECT\s*ANSWER\*?\*?)[\s:]*/i, '') });
  }

  return { sections };
}

/* ── Rendered structured answer ─────────────────────────────────── */
function StructuredAnswer({ text }) {
  const { sections } = parseStructuredResponse(text);

  return (
    <div className="rag-response">
      {sections.map((sec, i) => (
        <div key={i} className={`rag-section ${sec.key}`}>
          <div className="rag-section-label">
            <span>{sec.icon}</span> {sec.label}
          </div>
          <div className="rag-section-body">{sec.body}</div>
        </div>
      ))}
    </div>
  );
}

/* ── Chat interface ─────────────────────────────────────────────── */
export default function ChatInterface() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    const question = input.trim();
    if (!question || loading) return;

    setInput("");
    const textarea = document.getElementById("chat-input");
    if (textarea) textarea.style.height = "auto";

    setMessages((prev) => [...prev, { role: "user", content: question }]);
    setLoading(true);

    try {
      const res = await chat(question);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: res.answer, sources: res.sources },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "⚠️ Error: " + (err.response?.data?.detail || err.message) },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClearChat = () => {
    setMessages([]);
  };

  return (
    <div className="chat-container">
      {/* Header bar with clear button */}
      <div className="chat-header-bar">
        <div className="chat-header-info">
          <div className="chat-header-dot"></div>
          <span>RAG Assistant</span>
        </div>
        {messages.length > 0 && (
          <button
            id="clear-chat"
            className="btn-clear-chat"
            onClick={handleClearChat}
            title="Clear conversation"
          >
            <FiTrash2 />
            <span>Clear</span>
          </button>
        )}
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="empty-state">
            <div className="hero-logo-container">
              <img className="hero-logo" src="/logo.png" alt="Antigravity AI" />
              <div className="hero-logo-ring" />
            </div>
            <h3>What can I help you find?</h3>
            <p>Ask questions and get precise, source-grounded answers from your enterprise knowledge base</p>
            <div className="suggestion-chips">
              <button className="suggestion-chip" onClick={() => setInput("What is the travel per diem for Grade 7?")}>
                💼 Travel per diem rates
              </button>
              <button className="suggestion-chip" onClick={() => setInput("What is the leave policy for probation employees?")}>
                📅 Leave policy details
              </button>
              <button className="suggestion-chip" onClick={() => setInput("What is the procedure for a lost laptop?")}>
                💻 IT security procedures
              </button>
              <button className="suggestion-chip" onClick={() => setInput("What are the compliance requirements?")}>
                📋 Compliance requirements
              </button>
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`chat-bubble ${msg.role}`}>
            <div className="chat-avatar">
              {msg.role === "user" ? "👤" : "✦"}
            </div>
            <div className="chat-bubble-content">
              {msg.role === "assistant" ? (
                <StructuredAnswer text={msg.content} />
              ) : (
                <div className="user-message-text">{msg.content}</div>
              )}

              {msg.sources && msg.sources.length > 0 && (
                <details className="chat-sources">
                  <summary>📎 {msg.sources.length} source chunks retrieved</summary>
                  <div className="chat-sources-list">
                    {msg.sources.map((s, j) => (
                      <div key={j} className="chat-source-tag">
                        <span className="source-filename">{s.metadata?.filename || "Unknown"}</span>
                        {s.metadata?.page_no && (
                          <span className="source-page">Page {s.metadata.page_no}</span>
                        )}
                        {s.metadata?.section && (
                          <span className="source-section">{s.metadata.section}</span>
                        )}
                        {s.metadata?.chunk_id && (
                          <span className="source-chunk-id" title={s.metadata.chunk_id}>
                            ID: {s.metadata.chunk_id.substring(0, 8)}…
                          </span>
                        )}
                      </div>
                    ))}
                  </div>
                </details>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="chat-bubble assistant">
            <div className="chat-avatar">✦</div>
            <div className="chat-bubble-content">
              <div className="typing-indicator">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Floating input bar */}
      <div className="chat-input-area">
        <div className="chat-input-wrapper">
          <textarea
            id="chat-input"
            className="chat-input"
            rows={1}
            placeholder="Ask a question about your documents…"
            value={input}
            onChange={(e) => {
              setInput(e.target.value);
              e.target.style.height = "auto";
              e.target.style.height = Math.min(e.target.scrollHeight, 200) + "px";
            }}
            onKeyDown={handleKeyDown}
            disabled={loading}
            style={{ maxHeight: "200px", overflowY: "auto" }}
          />
          <button
            id="chat-send"
            className="btn-send"
            onClick={handleSend}
            disabled={loading || !input.trim()}
          >
            <FiSend />
          </button>
        </div>
      </div>
    </div>
  );
}
