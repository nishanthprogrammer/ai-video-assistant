export interface SourceChunk {
  start_sec: number;
  end_sec: number;
  text: string;
  label: string;
}

export interface ChatResponse {
  answer: string;
  sources: SourceChunk[];
}

export interface UploadResponse {
  video_id: string;
  status: "processing" | "ready" | "failed";
}

export interface VideoStatusResponse {
  video_id: string;
  status: "processing" | "ready" | "failed";
  chunk_count?: number | null;
  error?: string | null;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceChunk[];
}
