"use client";

import React, { useEffect, useRef } from "react";

interface AudioVisualizerProps {
  isListening: boolean;
}

export const AudioVisualizer: React.FC<AudioVisualizerProps> = ({ isListening }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const animationFrameRef = useRef<number | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let phase = 0;
    const barCount = 36;

    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const width = canvas.width;
      const height = canvas.height;
      const barWidth = width / barCount - 2;

      for (let i = 0; i < barCount; i++) {
        let barHeight = 4;
        if (isListening) {
          // Dynamic harmonic synthetic waveform simulation
          const wave = Math.sin(phase + i * 0.3) * Math.cos(phase * 0.5 + i * 0.2);
          barHeight = Math.max(6, Math.abs(wave) * (height * 0.75));
        }

        const x = i * (barWidth + 2);
        const y = (height - barHeight) / 2;

        const gradient = ctx.createLinearGradient(0, y, 0, y + barHeight);
        if (isListening) {
          gradient.addColorStop(0, "#10B981");
          gradient.addColorStop(1, "#065F46");
        } else {
          gradient.addColorStop(0, "#334155");
          gradient.addColorStop(1, "#1E293B");
        }

        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.roundRect(x, y, barWidth, barHeight, 3);
        ctx.fill();
      }

      phase += 0.12;
      animationFrameRef.current = requestAnimationFrame(render);
    };

    render();

    return () => {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
      }
    };
  }, [isListening]);

  return (
    <div className="w-full flex flex-col items-center justify-center p-3">
      <canvas
        ref={canvasRef}
        width={320}
        height={48}
        className="w-full max-w-[320px] h-[48px]"
      />
    </div>
  );
};
