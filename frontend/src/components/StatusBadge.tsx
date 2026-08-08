import type { ConnectionState, DataMode } from "../types";

interface Props {
  connection: ConnectionState;
  mode: DataMode;
}

export function StatusBadge({ connection, mode }: Props) {
  const label =
    connection === "connecting"
      ? "Connecting to live service"
      : connection === "offline"
        ? "Demo available · Live offline"
        : mode === "live"
          ? "Live EPA data"
          : "Interactive demo";
  return (
    <div className={`status-badge status-${connection} mode-${mode}`} aria-live="polite">
      <span className="status-dot" />
      {label}
    </div>
  );
}

