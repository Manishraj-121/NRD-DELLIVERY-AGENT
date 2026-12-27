import React, { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

const THEMES = {
  light: {
    bg: "radial-gradient(1200px 600px at 10% 0%, #eef2ff 0%, #f8fafc 45%, #f1f5f9 100%)",
    surface: "rgba(255, 255, 255, 0.88)",
    surfaceSolid: "#FFFFFF",
    surfaceAlt: "#F8FAFC",
    border: "#E2E8F0",
    borderSoft: "#F1F5F9",
    text: "#0F172A",
    textMuted: "#64748B",
    textFaint: "#94A3B8",
    navBg: "rgba(255,255,255,0.82)",
    shadow: "0 14px 36px -14px rgba(15,23,42,0.14)",
    tabActiveBg: "#0F172A",
    tabActiveFg: "#FFFFFF",
    rowHover: "#F8FAFC",
    rowSelected: "#EEF2FF",
    bubbleAgentBg: "#F1F5F9",
    bubbleAgentFg: "#0F172A",
    bubbleCustomerBg: "#059669",
    bubbleCustomerFg: "#FFFFFF",
  },
  dark: {
    bg: "radial-gradient(1200px 600px at 15% 0%, #1e1b4b 0%, #0f172a 48%, #020617 100%)",
    surface: "rgba(15, 23, 42, 0.72)",
    surfaceSolid: "#0F172A",
    surfaceAlt: "rgba(30, 41, 59, 0.55)",
    border: "rgba(148, 163, 184, 0.18)",
    borderSoft: "rgba(148, 163, 184, 0.10)",
    text: "#F8FAFC",
    textMuted: "#94A3B8",
    textFaint: "#64748B",
    navBg: "rgba(15, 23, 42, 0.78)",
    shadow: "0 20px 60px -15px rgba(0,0,0,0.75)",
    tabActiveBg: "#10B981",
    tabActiveFg: "#020617",
    rowHover: "rgba(30, 41, 59, 0.65)",
    rowSelected: "rgba(16, 185, 129, 0.14)",
    bubbleAgentBg: "rgba(30, 41, 59, 0.9)",
    bubbleAgentFg: "#E2E8F0",
    bubbleCustomerBg: "linear-gradient(135deg, #059669, #10b981)",
    bubbleCustomerFg: "#FFFFFF",
  },
};

const REASON_META = {
  UNREACHABLE:   { label: "Unreachable",   light: { bg: "#FEF3C7", fg: "#92400E", dot: "#D97706" }, dark: { bg: "rgba(245,158,11,0.16)", fg: "#FCD34D", dot: "#F59E0B" } },
  WRONG_ADDRESS: { label: "Wrong address", light: { bg: "#E0F2FE", fg: "#075985", dot: "#0284C7" }, dark: { bg: "rgba(56,189,248,0.16)", fg: "#7DD3FC", dot: "#38BDF8" } },
  NOT_ORDERED:   { label: "Not ordered",   light: { bg: "#FCE7F3", fg: "#9D174D", dot: "#DB2777" }, dark: { bg: "rgba(244,114,182,0.16)", fg: "#F9A8D4", dot: "#F472B6" } },
  REFUSED:       { label: "Refused",       light: { bg: "#F1F5F9", fg: "#475569", dot: "#64748B" }, dark: { bg: "rgba(148,163,184,0.16)", fg: "#CBD5E1", dot: "#94A3B8" } },
};

const STATE_META = {
  AWAITING_REPLY:   { label: "Awaiting reply", light: { bg: "#F0F9FF", fg: "#0369A1" }, dark: { bg: "rgba(56,189,248,0.16)", fg: "#7DD3FC" } },
  CLARIFYING:       { label: "Clarifying",     light: { bg: "#FEFCE8", fg: "#854D0E" }, dark: { bg: "rgba(250,204,21,0.16)", fg: "#FDE047" } },
  RESOLVED:         { label: "Resolved",       light: { bg: "#ECFDF5", fg: "#047857" }, dark: { bg: "rgba(16,185,129,0.18)", fg: "#6EE7B7" } },
  HANDOFF_TO_HUMAN: { label: "Needs human",    light: { bg: "#FFF1F2", fg: "#BE123C" }, dark: { bg: "rgba(244,63,94,0.18)", fg: "#FDA4AF" } },
  TIMED_OUT:        { label: "Timed out",      light: { bg: "#F8FAFC", fg: "#64748B" }, dark: { bg: "rgba(100,116,139,0.2)", fg: "#94A3B8" } },
};

export default function Ops() {
  const [themeName, setThemeName] = useState(() => localStorage.getItem("dellivery_theme") || "dark");
  const [sessions, setSessions] = useState([]);
  const [analytics, setAnalytics] = useState({});
  const [selected, setSelected] = useState(null);
  const [filter, setFilter] = useState("ALL");
  const [now, setNow] = useState(new Date());

  const T = THEMES[themeName];
  const isDark = themeName === "dark";

  useEffect(() => {
    localStorage.setItem("dellivery_theme", themeName);
  }, [themeName]);

  // 1-second live clock
  useEffect(() => {
    const clock = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(clock);
  }, []);

  // 5-second polling for sessions + analytics
  const load = () => {
    fetch(`${API}/ops/sessions`)
      .then(r => r.json())
      .then(setSessions)
      .catch(() => {});
    fetch(`${API}/ops/analytics`)
      .then(r => r.json())
      .then(setAnalytics)
      .catch(() => {});
  };

  useEffect(() => {
    load();
    const poll = setInterval(load, 5000);
    return () => clearInterval(poll);
  }, []);

  // Fetch transcript when a row is clicked
  const open = (id) =>
    fetch(`${API}/ops/sessions/${id}`)
      .then(r => r.json())
      .then(setSelected);

  // Auto-refresh transcript every 3s while inspector is open
  useEffect(() => {
    if (!selected?.session?.id) return;
    const sid = selected.session.id;
    const t = setInterval(() => {
      fetch(`${API}/ops/sessions/${sid}`)
        .then(r => r.json())
        .then(d => {
          if (d?.session) setSelected(d);
        })
        .catch(() => {});
    }, 3000);
    return () => clearInterval(t);
  }, [selected?.session?.id]);

  const filtered = filter === "ALL" ? sessions : sessions.filter(s => s.state === filter);

  const total = analytics.total || 0;
  const resolved = analytics.resolved || 0;
  const handoff = analytics.handoff || 0;
  const saved = analytics.rupees_recovered || 0;
  const rate = total ? Math.round((resolved / total) * 100) : 0;

  return (
    <div style={{
      minHeight: "100vh",
      background: T.bg,
      fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
      color: T.text,
      fontSize: 14,
      transition: "background .25s ease, color .25s ease",
      position: "relative",
      overflowX: "hidden",
    }}>
      {/* Ambient glow blobs (dark mode) */}
      {isDark && (
        <>
          <div style={{
            position: "fixed", width: 460, height: 460, borderRadius: "50%",
            background: "radial-gradient(circle, rgba(16,185,129,0.16), transparent 70%)",
            top: "-140px", left: "-120px", filter: "blur(20px)", pointerEvents: "none",
          }} />
          <div style={{
            position: "fixed", width: 480, height: 480, borderRadius: "50%",
            background: "radial-gradient(circle, rgba(99,102,241,0.18), transparent 70%)",
            bottom: "-160px", right: "-140px", filter: "blur(20px)", pointerEvents: "none",
          }} />
        </>
      )}

      {/* Top Nav */}
      <header style={{
        background: T.navBg,
        backdropFilter: "blur(16px)",
        borderBottom: `1px solid ${T.border}`,
        padding: "0 28px",
        height: 62,
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        position: "sticky",
        top: 0,
        zIndex: 20,
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{
            width: 34, height: 34, borderRadius: 10,
            background: isDark
              ? "linear-gradient(135deg, #10b981, #059669)"
              : "#0F172A",
            color: "#FFFFFF",
            display: "flex", alignItems: "center", justifyContent: "center",
            fontWeight: 800, fontSize: 15,
            boxShadow: isDark ? "0 0 18px rgba(16,185,129,0.45)" : "none",
          }}>D</div>
          <div>
            <div style={{ fontWeight: 700, fontSize: 14.5, letterSpacing: "-0.01em" }}>
              Dellivery
            </div>
            <div style={{ fontSize: 11, color: T.textMuted }}>
              NDR Recovery Ops
            </div>
          </div>

          <span style={{
            marginLeft: 8, fontSize: 11, fontWeight: 700,
            background: isDark ? "rgba(16,185,129,0.16)" : "#ECFDF5",
            color: isDark ? "#6EE7B7" : "#047857",
            padding: "3px 9px", borderRadius: 999,
            border: `1px solid ${isDark ? "rgba(16,185,129,0.35)" : "#D1FAE5"}`,
            display: "inline-flex", alignItems: "center", gap: 6,
          }}>
            <span style={{
              width: 6, height: 6, borderRadius: "50%",
              background: "#10B981",
              boxShadow: "0 0 8px #10B981",
            }} />
            Live
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          {/* Live 1-second clock ONLY */}
          <div style={{
            fontSize: 12.5,
            fontWeight: 700,
            color: T.text,
            background: T.surfaceAlt,
            border: `1px solid ${T.border}`,
            padding: "6px 12px",
            borderRadius: 9,
            fontVariantNumeric: "tabular-nums",
            letterSpacing: "0.02em",
          }}>
            {now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })}
          </div>

          <button
            onClick={() => setThemeName(isDark ? "light" : "dark")}
            style={{
              padding: "7px 13px",
              borderRadius: 9,
              border: `1px solid ${T.border}`,
              background: T.surfaceAlt,
              color: T.text,
              fontSize: 12.5,
              fontWeight: 600,
              cursor: "pointer",
            }}
          >
            {isDark ? "☀ Light" : "☾ Dark"}
          </button>

          <button onClick={load} style={{
            padding: "7px 13px",
            borderRadius: 9,
            border: `1px solid ${T.border}`,
            background: isDark ? "rgba(16,185,129,0.18)" : "#0F172A",
            color: isDark ? "#6EE7B7" : "#FFFFFF",
            fontSize: 12.5,
            fontWeight: 700,
            cursor: "pointer",
          }}>
            Refresh
          </button>
        </div>
      </header>

      <main style={{ maxWidth: 1360, margin: "0 auto", padding: "26px 28px", position: "relative", zIndex: 2 }}>
        {/* Heading */}
        <div style={{
          display: "flex", justifyContent: "space-between",
          alignItems: "flex-end", marginBottom: 22, flexWrap: "wrap", gap: 12,
        }}>
          <div>
            <h1 style={{ margin: 0, fontSize: 22, fontWeight: 800, letterSpacing: "-0.02em" }}>
              Today&apos;s NDR Queue
            </h1>
            <p style={{ margin: "5px 0 0", fontSize: 13, color: T.textMuted }}>
              First-attempt COD delivery failures · AI agent reaches customers in their language
            </p>
          </div>
          <div style={{ fontSize: 12, color: T.textMuted }}>
            Unit economics: <strong style={{ color: T.text }}>₹175</strong> RTO cost avoided per recovery
          </div>
        </div>

        {/* KPI Cards */}
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))",
          gap: 14,
          marginBottom: 22,
        }}>
          <Metric T={T} isDark={isDark} label="Captured NDRs" value={total} sub="From TMS webhook" accent={isDark ? "#38BDF8" : "#0F172A"} />
          <Metric T={T} isDark={isDark} label="Resolved by agent" value={resolved} sub={`${rate}% recovery rate`} accent={isDark ? "#34D399" : "#047857"} />
          <Metric T={T} isDark={isDark} label="Escalated to ops" value={handoff} sub="Human intervention" accent={isDark ? "#FB7185" : "#BE123C"} />
          <Metric T={T} isDark={isDark} label="RTO cost saved" value={`₹${saved.toLocaleString()}`} sub="Avoided ₹150–200 per RTO" accent={isDark ? "#FBBF24" : "#0F172A"} />
        </div>

        {/* Main Content */}
        <div style={{
          display: "grid",
          gridTemplateColumns: selected ? "1.55fr 1fr" : "1fr",
          gap: 18,
          alignItems: "start",
        }}>
          {/* Table panel */}
          <div style={{
            background: T.surface,
            backdropFilter: "blur(18px)",
            border: `1px solid ${T.border}`,
            borderRadius: 16,
            overflow: "hidden",
            boxShadow: T.shadow,
          }}>
            {/* Tabs */}
            <div style={{
              display: "flex", gap: 5,
              padding: "11px 14px",
              borderBottom: `1px solid ${T.border}`,
              background: T.surfaceAlt,
              overflowX: "auto",
            }}>
              {[
                ["ALL", `All (${sessions.length})`],
                ["AWAITING_REPLY", "Awaiting reply"],
                ["CLARIFYING", "Clarifying"],
                ["RESOLVED", "Resolved"],
                ["HANDOFF_TO_HUMAN", "Needs human"],
              ].map(([key, label]) => {
                const active = filter === key;
                return (
                  <button key={key} onClick={() => setFilter(key)} style={{
                    padding: "6px 13px",
                    borderRadius: 8,
                    border: active ? "none" : `1px solid ${T.border}`,
                    background: active ? T.tabActiveBg : "transparent",
                    color: active ? T.tabActiveFg : T.textMuted,
                    fontSize: 12.5,
                    fontWeight: 700,
                    cursor: "pointer",
                    whiteSpace: "nowrap",
                    boxShadow: active && isDark ? "0 0 16px rgba(16,185,129,0.35)" : "none",
                  }}>
                    {label}
                  </button>
                );
              })}
            </div>

            {/* Table */}
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
              <thead>
                <tr style={{ textAlign: "left" }}>
                  {["AWB", "Brand", "Failure reason", "Agent state", "Lang", "Turns"].map(h => (
                    <th key={h} style={{
                      padding: "12px 15px",
                      fontSize: 11,
                      fontWeight: 700,
                      color: T.textMuted,
                      textTransform: "uppercase",
                      letterSpacing: "0.05em",
                      borderBottom: `1px solid ${T.border}`,
                    }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filtered.map(s => {
                  const rMeta = REASON_META[s.reason] || {
                    label: s.reason,
                    light: { bg: "#F3F4F6", fg: "#374151", dot: "#6B7280" },
                    dark: { bg: "rgba(148,163,184,0.16)", fg: "#CBD5E1", dot: "#94A3B8" },
                  };
                  const sMeta = STATE_META[s.state] || {
                    label: s.state,
                    light: { bg: "#F3F4F6", fg: "#374151" },
                    dark: { bg: "rgba(148,163,184,0.16)", fg: "#CBD5E1" },
                  };
                  const rc = isDark ? rMeta.dark : rMeta.light;
                  const sc = isDark ? sMeta.dark : sMeta.light;
                  const active = selected?.session?.id === s.id;

                  return (
                    <tr key={s.id} onClick={() => open(s.id)} style={{
                      cursor: "pointer",
                      background: active ? T.rowSelected : "transparent",
                      borderBottom: `1px solid ${T.borderSoft}`,
                      transition: "background .12s",
                    }}
                    onMouseEnter={e => { if (!active) e.currentTarget.style.background = T.rowHover; }}
                    onMouseLeave={e => { if (!active) e.currentTarget.style.background = "transparent"; }}
                    >
                      <td style={{
                        padding: "13px 15px",
                        fontFamily: "ui-monospace, SFMono-Regular, monospace",
                        fontWeight: 700,
                      }}>
                        {s.awb}
                      </td>
                      <td style={{ padding: "13px 15px", color: T.textMuted }}>
                        {s.brand}
                      </td>
                      <td style={{ padding: "13px 15px" }}>
                        <span style={{
                          display: "inline-flex", alignItems: "center", gap: 6,
                          background: rc.bg, color: rc.fg,
                          padding: "3px 10px", borderRadius: 999,
                          fontSize: 12, fontWeight: 700,
                        }}>
                          <span style={{ width: 6, height: 6, borderRadius: "50%", background: rc.dot }} />
                          {rMeta.label}
                        </span>
                      </td>
                      <td style={{ padding: "13px 15px" }}>
                        <span style={{
                          background: sc.bg, color: sc.fg,
                          padding: "3px 10px", borderRadius: 8,
                          fontSize: 12, fontWeight: 700,
                        }}>
                          {sMeta.label}
                        </span>
                      </td>
                      <td style={{
                        padding: "13px 15px",
                        fontFamily: "ui-monospace, monospace",
                        fontSize: 12, color: T.textMuted, fontWeight: 600,
                      }}>
                        {s.language.toUpperCase()}
                      </td>
                      <td style={{
                        padding: "13px 15px",
                        color: T.textMuted,
                        fontVariantNumeric: "tabular-nums",
                      }}>
                        {s.turns}
                      </td>
                    </tr>
                  );
                })}
                {filtered.length === 0 && (
                  <tr>
                    <td colSpan={6} style={{ padding: 40, textAlign: "center", color: T.textFaint }}>
                      No sessions in this state
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Inspector */}
          {selected && (
            <div style={{
              background: T.surface,
              backdropFilter: "blur(18px)",
              border: `1px solid ${T.border}`,
              borderRadius: 16,
              overflow: "hidden",
              position: "sticky",
              top: 78,
              boxShadow: T.shadow,
            }}>
              <div style={{
                padding: "15px 17px",
                borderBottom: `1px solid ${T.border}`,
                display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10,
              }}>
                <div>
                  <div style={{
                    fontSize: 11, color: T.textMuted, fontWeight: 700,
                    textTransform: "uppercase", letterSpacing: "0.05em",
                  }}>
                    Live Transcript
                  </div>
                  <div style={{
                    fontFamily: "ui-monospace, monospace",
                    fontWeight: 700, fontSize: 14, marginTop: 2,
                  }}>
                    {selected.session.id}
                  </div>
                </div>

                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  {selected.session.chat_url && (
                    <a
                      href={selected.session.chat_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      style={{
                        textDecoration: "none",
                        padding: "7px 12px",
                        borderRadius: 8,
                        background: isDark ? "rgba(16,185,129,0.18)" : "#0F172A",
                        border: isDark ? "1px solid rgba(52,211,153,0.45)" : "none",
                        color: isDark ? "#6EE7B7" : "#FFFFFF",
                        fontSize: 12,
                        fontWeight: 700,
                        whiteSpace: "nowrap",
                      }}
                    >
                      Open Chat ↗
                    </a>
                  )}
                  <button onClick={() => setSelected(null)} style={{
                    border: `1px solid ${T.border}`, background: T.surfaceAlt,
                    borderRadius: 8, width: 30, height: 30,
                    cursor: "pointer", color: T.textMuted, fontWeight: 700,
                  }}>×</button>
                </div>
              </div>

              <div style={{
                padding: "10px 17px",
                background: T.surfaceAlt,
                borderBottom: `1px solid ${T.border}`,
                fontSize: 12,
                color: T.textMuted,
                display: "flex", gap: 14, flexWrap: "wrap",
              }}>
                <span>State: <strong style={{ color: T.text }}>{selected.session.state}</strong></span>
                {selected.session.slots && Object.keys(selected.session.slots).length > 0 && (
                  <span>Captured: <strong style={{ color: isDark ? "#6EE7B7" : "#047857" }}>
                    {Object.keys(selected.session.slots).join(", ")}
                  </strong></span>
                )}
              </div>

              <div style={{
                padding: 16,
                display: "flex", flexDirection: "column", gap: 10,
                maxHeight: 450, overflowY: "auto",
              }}>
                {selected.messages.map((m, i) => {
                  const customer = m.role === "customer";
                  return (
                    <div key={i} style={{
                      alignSelf: customer ? "flex-end" : "flex-start",
                      maxWidth: "86%",
                      background: customer ? T.bubbleCustomerBg : T.bubbleAgentBg,
                      color: customer ? T.bubbleCustomerFg : T.bubbleAgentFg,
                      padding: "10px 13px",
                      borderRadius: 13,
                      borderTopRightRadius: customer ? 3 : 13,
                      borderTopLeftRadius: customer ? 13 : 3,
                      fontSize: 13,
                      lineHeight: 1.45,
                      border: customer ? "none" : `1px solid ${T.border}`,
                      boxShadow: customer && isDark ? "0 6px 18px rgba(16,185,129,0.22)" : "none",
                    }}>
                      <div style={{
                        fontSize: 9.5, fontWeight: 800, textTransform: "uppercase",
                        letterSpacing: "0.06em",
                        opacity: customer ? 0.75 : 0.5,
                        marginBottom: 3,
                      }}>
                        {m.role}
                      </div>
                      {m.content}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

function Metric({ T, isDark, label, value, sub, accent }) {
  return (
    <div style={{
      background: T.surface,
      backdropFilter: "blur(16px)",
      border: `1px solid ${T.border}`,
      borderRadius: 16,
      padding: "17px 19px",
      boxShadow: T.shadow,
      position: "relative",
      overflow: "hidden",
    }}>
      <div style={{
        position: "absolute", top: 0, left: 0, right: 0, height: 3,
        background: isDark
          ? "linear-gradient(90deg, #10b981, #38bdf8)"
          : "linear-gradient(90deg, #0f172a, #64748b)",
        opacity: 0.85,
      }} />
      <div style={{ fontSize: 12, fontWeight: 700, color: T.textMuted }}>{label}</div>
      <div style={{
        fontSize: 29, fontWeight: 800, color: accent,
        margin: "6px 0 2px", letterSpacing: "-0.02em",
        fontVariantNumeric: "tabular-nums",
      }}>{value}</div>
      <div style={{ fontSize: 11.5, color: T.textFaint }}>{sub}</div>
    </div>
  );
}