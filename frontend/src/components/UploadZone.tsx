import type { ChangeEvent, DragEvent } from "react";

interface UploadZoneProps {
  onUpload: (file: File) => void;
  disabled?: boolean;
}

export function UploadZone({ onUpload, disabled }: UploadZoneProps) {
  const handleChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      onUpload(file);
    }
  };

  const handleDrop = (event: DragEvent<HTMLLabelElement>) => {
    event.preventDefault();
    if (disabled) return;
    const file = event.dataTransfer.files?.[0];
    if (file && file.type.startsWith("video/")) {
      onUpload(file);
    }
  };

  return (
    <label
      className={`upload-zone ${disabled ? "disabled" : ""}`}
      onDragOver={(e) => e.preventDefault()}
      onDrop={handleDrop}
    >
      <input
        type="file"
        accept="video/*"
        onChange={handleChange}
        disabled={disabled}
        hidden
      />
      <div className="upload-content">
        <p className="upload-title">Upload a lecture video</p>
        <p className="upload-subtitle">Drag and drop or click to browse (.mp4, .webm, .mov)</p>
      </div>
    </label>
  );
}
