export function StatusBadge({ status }) {
  const slug = (status || "").toLowerCase().replace(/\s+/g, "-");
  return <span className={`badge badge-${slug}`}>{status}</span>;
}

export function PriorityBadge({ priority }) {
  const slug = (priority || "").toLowerCase();
  return <span className={`badge badge-${slug}`}>{priority}</span>;
}
