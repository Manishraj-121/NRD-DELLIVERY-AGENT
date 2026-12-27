import React, { useEffect, useState, useRef } from "react";
import { useParams } from "react-router-dom";

const API =import.meta.env.VITE_API_URL || "http://localhost:8000";

const QUICK_REPLIES = {
  UNREACHABLE:   ["Redeliver today", "Redeliver tomorrow", "Pick a slot"],
  WRONG_ADDRESS: ["Keep current address", "Enter new address"],
  NOT_ORDERED:   ["Cancel order", "Investigate"],
  REFUSED:       [],
};

const REASON_PROMPT = {
  UNREACHABLE:   "Choose a redelivery slot",
  WRONG_ADDRESS: "Confirm or edit delivery address",
  NOT_ORDERED:   "Cancel or flag for investigation",
  REFUSED:       "Agent handoff",
};

export default function Chat() {
  const { token } = useParams();
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");
  const [state, setState] = useState("");
  const [reason, setReason] = useState("");
  const [lang, setLang] = useState("en");
  const [sending, setSending] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    fetch(`${API}/chat/${token}`)
      .then(r => r.json())
      .then(d => {
        const cleaned = (d.messages || []).filter(
          m => m.content && m.content.trim() !== ""
        );
        setMsgs(cleaned);
        setState(d.state || "");
        setReason(d.reason || "");
        setLang(d.language || "en");
      });
  }, [token]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [msgs, sending]);

  const send = async (customText) => {
    const body = (customText ?? text).trim();
    if (!body || sending) return;

    setText("");
    setSending(true);
    setMsgs(m => [...m, { role: "customer", content: body, at: new Date() }]);

    try {
      const res = await fetch(`${API}/chat/message`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, text: body }),
      }).then(r => r.json());

      const replyText =
        res.reply && res.reply.trim() !== ""
          ? res.reply
          : "Please reply so we can help with your delivery.";

      setMsgs(m => [...m, { role: "agent", content: replyText, at: new Date() }]);
      if (res.state) setState(res.state);
      if (res.language) setLang(res.language);
    } catch {
      setMsgs(m => [
        ...m,
        { role: "agent", content: "Connection error. Please try again.", at: new Date() },
      ]);
    }

    setSending(false);
  };

  const quick = QUICK_REPLIES[reason] || [];
  const isResolved = state === "RESOLVED";
  const timeStr = (d) =>
    d ? new Date(d).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "";

  return (
    <div style={{
      height: "100vh",
      width: "100vw",
      background: "#060B18",
      backgroundImage:
        "radial-gradient(rgba(52,211,153,0.12) 1px, transparent 1px), radial-gradient(circle at 20% 20%, rgba(16,185,129,0.16), transparent 45%), radial-gradient(circle at 80% 80%, rgba(56,189,248,0.14), transparent 45%)",
      backgroundSize: "24px 24px, 100% 100%, 100% 100%",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      padding: 16,
      boxSizing: "border-box",
      fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
    }}>
      {/* Main Card */}
      <div style={{
        width: "100%",
        maxWidth: 440,
        height: "min(680px, calc(100vh - 32px))",
        background: "#0D1526",
        border: "1px solid rgba(52,211,153,0.28)",
        borderRadius: 22,
        boxShadow: "0 24px 70px rgba(0,0,0,0.65), 0 0 0 1px rgba(255,255,255,0.04) inset",
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
      }}>
        {/* Header */}
        <div style={{
          padding: "14px 16px",
          background: "linear-gradient(135deg, #064E3B 0%, #0F172A 100%)",
          borderBottom: "1px solid rgba(52,211,153,0.25)",
          display: "flex",
          alignItems: "center",
          gap: 12,
          flexShrink: 0,
        }}>
          <div style={{
            width: 40, height: 40, borderRadius: 12,
            background: "linear-gradient(135deg, #10B981, #059669)",
            color: "#fff",
            display: "flex", alignItems: "center", justifyContent: "center",
            fontWeight: 800, fontSize: 16,
            boxShadow: "0 0 18px rgba(16,185,129,0.45)",
          }}>
            D
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ color: "#F8FAFC", fontWeight: 700, fontSize: 15, display: "flex", alignItems: "center", gap: 6 }}>
              Dellivery AI Concierge
              <span style={{
                fontSize: 10, fontWeight: 800, padding: "2px 6px", borderRadius: 5,
                background: "rgba(16,185,129,0.2)", color: "#6EE7B7",
                border: "1px solid rgba(16,185,129,0.4)",
              }}>AI</span>
            </div>
            <div style={{ color: "#94A3B8", fontSize: 12, marginTop: 2 }}>
              {isResolved ? "✓ Delivery issue resolved · Ask follow-up anytime" : "Online · Automated resolution"}
            </div>
          </div>
          <span style={{
            background: "rgba(255,255,255,0.08)",
            border: "1px solid rgba(255,255,255,0.14)",
            color: "#E2E8F0",
            padding: "4px 9px", borderRadius: 7,
            fontSize: 11, fontWeight: 700,
          }}>
            {lang.toUpperCase()}
          </span>
        </div>

        {/* Context bar */}
        {reason && (
          <div style={{
            padding: "8px 16px",
            background: "rgba(16,185,129,0.08)",
            borderBottom: "1px solid rgba(52,211,153,0.16)",
            display: "flex", justifyContent: "space-between", alignItems: "center",
            fontSize: 12, color: "#CBD5E1", flexShrink: 0,
          }}>
            <span>
              {isResolved ? "Resolved · " : "Needed: "}
              <strong style={{ color: "#6EE7B7" }}>
                {isResolved ? "Ask a follow-up if anything changed" : (REASON_PROMPT[reason] || "Reply to continue")}
              </strong>
            </span>
            <span style={{
              width: 7, height: 7, borderRadius: "50%",
              background: isResolved ? "#94A3B8" : "#34D399",
              boxShadow: isResolved ? "none" : "0 0 8px #34D399",
            }} />
          </div>
        )}

        {/* Messages area */}
        <div style={{
          flex: 1,
          padding: "16px 14px",
          overflowY: "auto",
          display: "flex",
          flexDirection: "column",
          gap: 10,
          background: "#080F1E",
        }}>
          {msgs.map((m, i) => {
            const customer = m.role === "customer";
            return (
              <div key={i} style={{
                alignSelf: customer ? "flex-end" : "flex-start",
                maxWidth: "86%",
                background: customer
                  ? "linear-gradient(135deg, #059669 0%, #10B981 100%)"
                  : "#162238",
                color: "#F8FAFC",
                padding: "10px 13px 6px",
                borderRadius: 14,
                borderTopRightRadius: customer ? 3 : 14,
                borderTopLeftRadius: customer ? 14 : 3,
                border: customer ? "none" : "1px solid rgba(148,163,184,0.18)",
                fontSize: 13.5,
                lineHeight: 1.45,
                wordBreak: "break-word",
              }}>
                <div>{m.content}</div>
                <div style={{
                  fontSize: 10, color: customer ? "rgba(255,255,255,0.8)" : "#94A3B8",
                  textAlign: "right", marginTop: 4,
                }}>
                  {timeStr(m.at || m.created_at) || "now"} {customer ? "✓✓" : ""}
                </div>
              </div>
            );
          })}
          {sending && (
            <div style={{
              alignSelf: "flex-start",
              background: "#162238",
              border: "1px solid rgba(148,163,184,0.18)",
              color: "#94A3B8",
              padding: "8px 13px",
              borderRadius: 14,
              fontSize: 12.5,
            }}>
              AI is replying...
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Quick replies */}
        {quick.length > 0 && (
          <div style={{
            padding: "9px 14px",
            background: "#0D1526",
            borderTop: "1px solid rgba(148,163,184,0.14)",
            display: "flex", gap: 8, flexWrap: "wrap",
            flexShrink: 0,
          }}>
            {quick.map(q => (
              <button key={q} onClick={() => send(q)} disabled={sending} style={{
                padding: "6px 12px",
                borderRadius: 999,
                border: "1px solid rgba(52,211,153,0.45)",
                background: "rgba(16,185,129,0.12)",
                color: "#A7F3D0",
                fontSize: 12, fontWeight: 600, cursor: "pointer",
              }}>
                {q}
              </button>
            ))}
          </div>
        )}

        {/* Input bar — never locked, allows follow-up even after resolved */}
        <div style={{
          padding: "10px 12px",
          background: "#0D1526",
          borderTop: "1px solid rgba(148,163,184,0.14)",
          display: "flex", gap: 8, alignItems: "center",
          flexShrink: 0,
        }}>
          <input
            value={text}
            onChange={e => setText(e.target.value)}
            onKeyDown={e => e.key === "Enter" && send()}
            placeholder={isResolved ? "Ask a follow-up (e.g. why?)..." : "Type your reply..."}
            disabled={sending}
            style={{
              flex: 1,
              padding: "10px 14px",
              borderRadius: 999,
              border: "1px solid rgba(148,163,184,0.25)",
              background: "#162238",
              color: "#F8FAFC",
              fontSize: 13.5,
              outline: "none",
            }}
          />
          <button
            onClick={() => send()}
            disabled={sending}
            style={{
              width: 40, height: 40,
              borderRadius: "50%",
              border: "none",
              background: "linear-gradient(135deg, #10B981, #059669)",
              color: "#fff",
              fontSize: 15,
              cursor: "pointer",
              display: "flex", alignItems: "center", justifyContent: "center",
              boxShadow: "0 0 16px rgba(16,185,129,0.45)",
              flexShrink: 0,
            }}
          >
            ➤
          </button>
        </div>
      </div>
    </div>
  );
}