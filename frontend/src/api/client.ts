import type { ChatResponse, UploadResponse, VideoStatusResponse } from "../types";

const API_BASE = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

function apiUrl(path: string): string {
  return `${API_BASE}${path}`;
}

function networkErrorMessage(context: string): string {
  if (!API_BASE) {
    return `${context}: API URL is not configured. Set VITE_API_URL on Vercel and redeploy.`;
  }
  return `${context}: Could not reach the backend at ${API_BASE}. Check that uvicorn and ngrok are running, CORS_ORIGINS includes your Vercel URL, and VITE_API_URL has no trailing slash.`;
}

function withApiHeaders(init?: RequestInit): RequestInit {
  const headers = new Headers(init?.headers);
  if (API_BASE.includes("ngrok")) {
    headers.set("ngrok-skip-browser-warning", "69420");
  }
  return { ...init, headers };
}

async function apiFetch(input: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(input, withApiHeaders(init));
  } catch {
    throw new Error(networkErrorMessage("Network error"));
  }
}

export async function uploadVideo(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await apiFetch(apiUrl("/videos/upload"), {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "Upload failed");
  }

  return response.json();
}

export async function getVideoStatus(videoId: string): Promise<VideoStatusResponse> {
  const response = await apiFetch(apiUrl(`/videos/${videoId}/status`));
  if (!response.ok) {
    throw new Error("Failed to fetch video status");
  }
  return response.json();
}

export function getVideoStreamUrl(videoId: string): string {
  return apiUrl(`/videos/${videoId}/stream`);
}

/** ngrok blocks <video src> without the skip header; fetch + blob URL works around that. */
export async function resolveVideoStreamUrl(videoId: string): Promise<string> {
  const url = getVideoStreamUrl(videoId);
  if (!url.includes("ngrok")) {
    return url;
  }

  const response = await apiFetch(url);
  if (!response.ok) {
    throw new Error("Failed to load video stream");
  }

  const blob = await response.blob();
  return URL.createObjectURL(blob);
}

export async function sendChatMessage(
  videoId: string,
  question: string,
): Promise<ChatResponse> {
  const response = await apiFetch(apiUrl(`/videos/${videoId}/chat`), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    const detail =
      typeof payload.detail === "string"
        ? payload.detail
        : Array.isArray(payload.detail)
          ? payload.detail.map((item: { msg?: string }) => item.msg).join(", ")
          : "Chat request failed";
    throw new Error(detail);
  }

  return response.json();
}

export async function pollUntilReady(
  videoId: string,
  onTick?: (status: VideoStatusResponse) => void,
  intervalMs = 3000,
): Promise<VideoStatusResponse> {
  while (true) {
    const status = await getVideoStatus(videoId);
    onTick?.(status);

    if (status.status === "ready" || status.status === "failed") {
      return status;
    }

    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
}
