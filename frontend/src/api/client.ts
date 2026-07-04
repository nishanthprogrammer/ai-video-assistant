import type { ChatResponse, UploadResponse, VideoStatusResponse } from "../types";

const API_BASE = import.meta.env.VITE_API_URL ?? "";

function apiUrl(path: string): string {
  return `${API_BASE}${path}`;
}

function networkErrorMessage(context: string): string {
  if (!API_BASE) {
    return `${context}: API URL is not configured. Set VITE_API_URL on Vercel and redeploy.`;
  }
  return `${context}: Could not reach the backend at ${API_BASE}. Check that Render is running, CORS_ORIGINS includes your Vercel URL, and the service is not cold-starting.`;
}

async function apiFetch(input: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(input, init);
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
  return `${API_BASE}/videos/${videoId}/stream`;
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
