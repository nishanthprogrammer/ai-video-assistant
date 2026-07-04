import { forwardRef } from "react";

interface VideoPlayerProps {
  src: string;
}

export const VideoPlayer = forwardRef<HTMLVideoElement, VideoPlayerProps>(
  function VideoPlayer({ src }, ref) {
    return (
      <div className="video-wrapper">
        <video ref={ref} className="video-player" src={src} controls />
      </div>
    );
  },
);
