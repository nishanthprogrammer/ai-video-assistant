import { useEffect, useRef, useState } from "react";

import {
  pollUntilReady,
  resolveVideoStreamUrl,
  sendChatMessage,
  uploadVideo,
} from "./api/client";
import { ChatPanel } from "./components/ChatPanel";
import { ProcessingBanner } from "./components/ProcessingBanner";
import { UploadZone } from "./components/UploadZone";
import { VideoPlayer } from "./components/VideoPlayer";
import type { ChatMessage } from "./types";
import "./App.css";

type AppPhase = "idle" | "uploading" | "processing" | "ready" | "failed";

function App() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [phase, setPhase] = useState<AppPhase>("idle");
  const [videoId, setVideoId] = useState<string | null>(null);
  const [streamUrl, setStreamUrl] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (streamUrl?.startsWith("blob:")) {
        URL.revokeObjectURL(streamUrl);
      }
    };
  }, [streamUrl]);

  const handleUpload = async (file: File) => {
    setPhase("uploading");
    setError(null);
    setMessages([]);
    setStatusMessage("Uploading video...");

    try {
      const uploadResult = await uploadVideo(file);
      setVideoId(uploadResult.video_id);
      setStreamUrl(await resolveVideoStreamUrl(uploadResult.video_id));

      if (uploadResult.status === "ready") {
        setPhase("ready");
        return;
      }

      setPhase("processing");
      setStatusMessage("Transcribing your video... this may take 2-5 minutes.");

      const finalStatus = await pollUntilReady(uploadResult.video_id, (status) => {
        if (status.status === "processing") {
          setStatusMessage("Transcribing and indexing your video...");
        }
      });

      if (finalStatus.status === "failed") {
        setPhase("failed");
        setError(finalStatus.error || "Video processing failed.");
        return;
      }

      setPhase("ready");
    } catch (err) {
      setPhase("failed");
      setError(err instanceof Error ? err.message : "Something went wrong.");
    }
  };

  const handleSeek = (seconds: number) => {
    const video = videoRef.current;
    if (!video) return;
    video.currentTime = seconds;
    void video.play();
  };

  const handleSend = async (question: string) => {
    if (!videoId) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: question,
    };
    setMessages((prev) => [...prev, userMessage]);
    setChatLoading(true);
    setError(null);

    try {
      const response = await sendChatMessage(videoId, question);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer,
          sources: response.sources,
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chat failed.");
    } finally {
      setChatLoading(false);
    }
  };

  const isBusy = phase === "uploading" || phase === "processing";

  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>Video Q&amp;A Assistant</h1>
          <p>Upload a lecture, ask questions, jump to the exact moment in the video.</p>
        </div>
      </header>

      {phase === "idle" && <UploadZone onUpload={handleUpload} />}

      {(phase === "uploading" || phase === "processing") && (
        <ProcessingBanner message={statusMessage} />
      )}

      {phase === "failed" && (
        <div className="failed-state">
          <ProcessingBanner message="" error={error} />
          <UploadZone onUpload={handleUpload} />
        </div>
      )}

      {phase === "ready" && streamUrl && (
        <main className="workspace">
          <section className="player-section">
            <VideoPlayer ref={videoRef} src={streamUrl} />
          </section>
          <section className="chat-section">
            <ChatPanel
              messages={messages}
              loading={chatLoading}
              onSend={handleSend}
              onSeek={handleSeek}
            />
          </section>
        </main>
      )}

      {isBusy && streamUrl && (
        <main className="workspace dimmed">
          <section className="player-section">
            <VideoPlayer ref={videoRef} src={streamUrl} />
          </section>
        </main>
      )}

      {error && phase === "ready" && <div className="inline-error">{error}</div>}
    </div>
  );
}

export default App;
