"use client";

import { useEffect, useState, useCallback } from "react";

interface Incident {
  IncidentID: string;
  type: string;
  severity: string;
  count: number;
  root_cause: string;
  suggested_action: string;
  timestamp: number;
  remediation?: {
    action: string;
    safe: boolean;
    status: string;
  };
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function severityBadgeClass(severity: string): string {
  switch (severity.toUpperCase()) {
    case "CRITICAL": return "badge badge-critical";
    case "HIGH": return "badge badge-high";
    case "MEDIUM": return "badge badge-medium";
    case "LOW": return "badge badge-low";
    default: return "badge badge-low";
  }
}

function formatTimestamp(ts: number): string {
  if (!ts) return "—";
  const date = new Date(ts * 1000);
  return date.toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  });
}

function severityOrder(s: string): number {
  switch (s.toUpperCase()) {
    case "CRITICAL": return 0;
    case "HIGH": return 1;
    case "MEDIUM": return 2;
    case "LOW": return 3;
    default: return 4;
  }
}

export default function Dashboard() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastRefresh, setLastRefresh] = useState<Date>(new Date());

  const fetchIncidents = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/incidents`);
      if (!res.ok) throw new Error(`API returned ${res.status}`);
      const data: Incident[] = await res.json();
      data.sort((a, b) => {
        const sevDiff = severityOrder(a.severity) - severityOrder(b.severity);
        if (sevDiff !== 0) return sevDiff;
        return (b.timestamp || 0) - (a.timestamp || 0);
      });
      setIncidents(data);
      setError(null);
      setLastRefresh(new Date());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchIncidents();
    const interval = setInterval(fetchIncidents, 30000);
    return () => clearInterval(interval);
  }, [fetchIncidents]);

  const totalIncidents = incidents.length;
  const criticalCount = incidents.filter(i => i.severity === "CRITICAL").length;
  const highCount = incidents.filter(i => i.severity === "HIGH").length;
  const medLowCount = incidents.filter(i => i.severity === "MEDIUM" || i.severity === "LOW").length;

  return (
    <div style={{ minHeight: "100vh" }}>
      {/* Header — dark bar */}
      <header style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "14px 32px",
        background: "#1A1A1A",
        color: "#FFFFFF",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
          <div style={{
            width: "30px",
            height: "30px",
            borderRadius: "6px",
            background: "rgba(255,255,255,0.1)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "#FFFFFF",
            fontWeight: 700,
            fontSize: "14px",
          }}>S</div>
          <span style={{ fontSize: "1rem", fontWeight: 600 }}>
            Sentinel
          </span>
          <span style={{
            fontSize: "0.7rem",
            color: "rgba(255,255,255,0.5)",
            background: "rgba(255,255,255,0.08)",
            padding: "2px 8px",
            borderRadius: "4px",
          }}>
            Dashboard
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
            <div className="pulse-dot" style={{
              width: "7px",
              height: "7px",
              borderRadius: "50%",
              background: error ? "#F85149" : "#3FB950",
            }} />
            <span style={{ fontSize: "0.8rem", color: "rgba(255,255,255,0.6)" }}>
              {error ? "Disconnected" : "Live"}
            </span>
          </div>
          <span style={{ fontSize: "0.7rem", color: "rgba(255,255,255,0.35)" }}>
            Updated {lastRefresh.toLocaleTimeString()}
          </span>
        </div>
      </header>

      {/* Main Content */}
      <main style={{ padding: "32px", maxWidth: "1400px", margin: "0 auto" }}>

        {/* Error Banner */}
        {error && (
          <div style={{
            marginBottom: "24px",
            padding: "12px 16px",
            borderRadius: "8px",
            background: "var(--severity-critical-bg)",
            border: "1px solid rgba(207, 34, 46, 0.25)",
            color: "var(--severity-critical)",
            fontSize: "0.875rem",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}>
            <span>⚠ Unable to connect to API: {error}</span>
            <button onClick={fetchIncidents} style={{
              background: "none",
              border: "1px solid var(--severity-critical)",
              color: "var(--severity-critical)",
              padding: "4px 12px",
              borderRadius: "6px",
              cursor: "pointer",
              fontSize: "0.8rem",
            }}>Retry</button>
          </div>
        )}

        {/* Stats Row */}
        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(4, 1fr)",
          gap: "16px",
          marginBottom: "32px",
        }}>
          <StatCard
            label="Total Incidents"
            value={loading ? "—" : String(totalIncidents)}
            accentColor="var(--accent)"
            loading={loading}
          />
          <StatCard
            label="Critical"
            value={loading ? "—" : String(criticalCount)}
            accentColor="var(--severity-critical)"
            loading={loading}
          />
          <StatCard
            label="High"
            value={loading ? "—" : String(highCount)}
            accentColor="var(--severity-high)"
            loading={loading}
          />
          <StatCard
            label="Medium / Low"
            value={loading ? "—" : String(medLowCount)}
            accentColor="var(--severity-medium)"
            loading={loading}
          />
        </div>

        {/* Incidents Table */}
        <div className="card" style={{ padding: 0, overflow: "hidden" }}>
          <div style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "16px 20px",
            borderBottom: "1px solid var(--border-color)",
          }}>
            <h2 style={{ fontSize: "0.95rem", fontWeight: 600, margin: 0 }}>
              Incident Log
            </h2>
            <span style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
              {totalIncidents} {totalIncidents === 1 ? "record" : "records"}
            </span>
          </div>

          {loading ? (
            <div style={{ padding: "20px" }}>
              {[1, 2, 3, 4].map(i => (
                <div key={i} className="skeleton" style={{ height: "44px", marginBottom: "8px" }} />
              ))}
            </div>
          ) : incidents.length === 0 ? (
            <div style={{
              padding: "60px 20px",
              textAlign: "center",
              color: "var(--text-muted)",
            }}>
              <div style={{ fontSize: "2rem", marginBottom: "8px" }}>🛡️</div>
              <p style={{ margin: 0 }}>No incidents detected. All systems operational.</p>
            </div>
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table className="incident-table">
                <thead>
                  <tr>
                    <th>Type</th>
                    <th>Severity</th>
                    <th>Count</th>
                    <th>Root Cause</th>
                    <th>Remediation</th>
                    <th>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {incidents.map((incident) => (
                    <tr key={incident.IncidentID}>
                      <td>{incident.type}</td>
                      <td>
                        <span className={severityBadgeClass(incident.severity)}>
                          {incident.severity}
                        </span>
                      </td>
                      <td style={{ fontWeight: 600 }}>
                        {incident.count}
                      </td>
                      <td>{incident.root_cause}</td>
                      <td>
                        {incident.remediation ? (
                          <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
                            <span style={{ fontSize: "1rem" }}>⛑️</span>
                            <span style={{ fontSize: "0.8rem", color: "var(--text-primary)" }}>
                              {incident.remediation.action}
                            </span>
                          </div>
                        ) : (
                          <span style={{ color: "var(--text-muted)", fontSize: "0.8rem" }}>—</span>
                        )}
                      </td>
                      <td style={{
                        whiteSpace: "nowrap",
                        fontSize: "0.8rem",
                        color: "var(--text-muted)",
                      }}>
                        {formatTimestamp(incident.timestamp)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

function StatCard({
  label,
  value,
  accentColor,
  loading,
}: {
  label: string;
  value: string;
  accentColor: string;
  loading: boolean;
}) {
  return (
    <div className="card" style={{ position: "relative", overflow: "hidden" }}>
      {/* Accent bar */}
      <div style={{
        position: "absolute",
        top: 0,
        left: 0,
        right: 0,
        height: "3px",
        background: accentColor,
        opacity: 0.6,
      }} />
      <div style={{ paddingTop: "4px" }}>
        <div className="stat-label" style={{ marginBottom: "8px" }}>{label}</div>
        {loading ? (
          <div className="skeleton" style={{ width: "60px", height: "32px" }} />
        ) : (
          <div className="stat-value" style={{ color: accentColor }}>{value}</div>
        )}
      </div>
    </div>
  );
}
