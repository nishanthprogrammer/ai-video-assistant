import type { SourceChunk } from "../types";

interface TimestampChipProps {
  source: SourceChunk;
  onSeek: (seconds: number) => void;
}

export function TimestampChip({ source, onSeek }: TimestampChipProps) {
  return (
    <button
      type="button"
      className="timestamp-chip"
      onClick={() => onSeek(source.start_sec)}
      title={source.text}
    >
      {source.label}
    </button>
  );
}
