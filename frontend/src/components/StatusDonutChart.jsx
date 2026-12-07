export function StatusDonutChart({ stats }) {
  const total = stats?.total || 0;
  const segments = [
    { label: "Open", value: stats?.open || 0, color: "#3b82f6" },
    { label: "Assigned", value: stats?.assigned || 0, color: "#8b5cf6" },
    { label: "In Progress", value: stats?.in_progress || 0, color: "#f59e0b" },
    { label: "Resolved", value: stats?.resolved || 0, color: "#16a34a" },
    { label: "Closed", value: stats?.closed || 0, color: "#64748b" },
  ];

  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  let cumulative = 0;

  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Request Status Distribution</h3>
      <div style={{ display: "flex", alignItems: "center", gap: "1.5rem", flexWrap: "wrap" }}>
        <svg width="140" height="140" viewBox="0 0 140 140" role="img" aria-label="Status distribution">
          <circle cx="70" cy="70" r={radius} fill="none" stroke="#e2e8f0" strokeWidth="18" />
          {total > 0 &&
            segments.map((seg) => {
              const fraction = seg.value / total;
              const dash = fraction * circumference;
              const offset = -cumulative * circumference;
              cumulative += fraction;
              return (
                <circle
                  key={seg.label}
                  cx="70"
                  cy="70"
                  r={radius}
                  fill="none"
                  stroke={seg.color}
                  strokeWidth="18"
                  strokeDasharray={`${dash} ${circumference - dash}`}
                  strokeDashoffset={offset}
                  transform="rotate(-90 70 70)"
                />
              );
            })}
          <text x="70" y="68" textAnchor="middle" fontSize="22" fontWeight="700" fill="#1e293b">
            {total}
          </text>
          <text x="70" y="86" textAnchor="middle" fontSize="11" fill="#64748b">
            Requests
          </text>
        </svg>

        <ul style={{ listStyle: "none", padding: 0, margin: 0, flex: 1 }}>
          {segments.map((seg) => {
            const pct = total > 0 ? Math.round((seg.value / total) * 100) : 0;
            return (
              <li
                key={seg.label}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "0.4rem",
                  fontSize: "0.875rem",
                }}
              >
                <span style={{ display: "flex", alignItems: "center", gap: "0.45rem" }}>
                  <span
                    style={{
                      width: 10,
                      height: 10,
                      borderRadius: "50%",
                      background: seg.color,
                      display: "inline-block",
                    }}
                  />
                  {seg.label}
                </span>
                <span style={{ color: "var(--muted)" }}>
                  {seg.value} ({pct}%)
                </span>
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
