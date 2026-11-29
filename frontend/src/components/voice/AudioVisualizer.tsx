"use client";

import React, { useEffect, useRef, useState } from "react";

export interface AudioAnalyserData {
  audioLevel: number;
  bandLevels: [number, number, number, number, number];
  analyserSupported: boolean;
}

const ZERO_BANDS: [number, number, number, number, number] = [0, 0, 0, 0, 0];

/**
 * useAudioAnalyser — Real-time Web Audio API AnalyserNode hook.
 * Captures actual microphone amplitude and speech frequency bands ONLY while
 * `isListening` is true. Never simulates activity when microphone is inactive.
 */
export function useAudioAnalyser(isListening: boolean): AudioAnalyserData {
  const [audioLevel, setAudioLevel] = useState<number>(0);
  const [bandLevels, setBandLevels] =
    useState<[number, number, number, number, number]>(ZERO_BANDS);
  const [analyserSupported, setAnalyserSupported] = useState<boolean>(true);

  const rafRef = useRef<number | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const ctxRef = useRef<AudioContext | null>(null);

  useEffect(() => {
    let cancelled = false;

    const cleanup = () => {
      if (rafRef.current !== null) {
        cancelAnimationFrame(rafRef.current);
        rafRef.current = null;
      }
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
      }
      if (ctxRef.current) {
        ctxRef.current.close().catch(() => {});
        ctxRef.current = null;
      }
      setAudioLevel(0);
      setBandLevels(ZERO_BANDS);
    };

    if (!isListening) {
      cleanup();
      return;
    }

    if (
      typeof window === "undefined" ||
      !navigator.mediaDevices?.getUserMedia
    ) {
      setAnalyserSupported(false);
      return;
    }

    const startAnalyser = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          audio: {
            echoCancellation: true,
            noiseSuppression: true,
          },
        });
        if (cancelled) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        streamRef.current = stream;

        const AudioCtx =
          window.AudioContext ||
          (window as unknown as { webkitAudioContext: typeof AudioContext })
            .webkitAudioContext;
        if (!AudioCtx) {
          setAnalyserSupported(false);
          return;
        }

        const audioCtx = new AudioCtx();
        ctxRef.current = audioCtx;
        const source = audioCtx.createMediaStreamSource(stream);
        const analyser = audioCtx.createAnalyser();
        analyser.fftSize = 64;
        analyser.smoothingTimeConstant = 0.72;
        source.connect(analyser);

        const dataArray = new Uint8Array(analyser.frequencyBinCount);

        const sample = () => {
          if (cancelled) return;
          analyser.getByteFrequencyData(dataArray);

          // Voice speech energy sits mostly in bins 1..14 of a 32-bin FFT
          const b0 = Math.min(1, ((dataArray[1] || 0) + (dataArray[2] || 0)) / (2 * 185));
          const b1 = Math.min(1, ((dataArray[3] || 0) + (dataArray[4] || 0)) / (2 * 185));
          const b2 = Math.min(1, ((dataArray[5] || 0) + (dataArray[6] || 0)) / (2 * 185));
          const b3 = Math.min(1, ((dataArray[7] || 0) + (dataArray[8] || 0)) / (2 * 185));
          const b4 = Math.min(1, ((dataArray[9] || 0) + (dataArray[10] || 0)) / (2 * 185));

          const avg = (b0 + b1 + b2 + b3 + b4) / 5;
          // Small noise floor gate so room silence stays calm at 0
          const gated = avg < 0.04 ? 0 : avg;

          setAudioLevel(gated);
          setBandLevels(
            gated === 0
              ? ZERO_BANDS
              : [
                  b0 < 0.04 ? 0 : b0,
                  b1 < 0.04 ? 0 : b1,
                  b2 < 0.04 ? 0 : b2,
                  b3 < 0.04 ? 0 : b3,
                  b4 < 0.04 ? 0 : b4,
                ]
          );

          rafRef.current = requestAnimationFrame(sample);
        };

        rafRef.current = requestAnimationFrame(sample);
      } catch {
        // Gracefully degrade without failing speech recognition if concurrent mic stream blocked
        setAnalyserSupported(false);
        setAudioLevel(0);
        setBandLevels(ZERO_BANDS);
      }
    };

    startAnalyser();

    return () => {
      cancelled = true;
      cleanup();
    };
  }, [isListening]);

  return { audioLevel, bandLevels, analyserSupported };
}

interface AudioVisualizerProps {
  isListening: boolean;
  audioLevel: number;
  bandLevels: [number, number, number, number, number];
}

/**
 * Accessible compact meter reflecting real microphone levels.
 */
export const AudioVisualizer: React.FC<AudioVisualizerProps> = ({
  isListening,
  audioLevel,
  bandLevels,
}) => {
  if (!isListening) return null;

  return (
    <div
      className="flex items-center justify-center gap-1.5 h-6"
      role="status"
      aria-label={`Microphone input level ${Math.round(audioLevel * 100)} percent`}
    >
      {bandLevels.map((lvl, idx) => {
        const px = Math.round(6 + lvl * 16);
        return (
          <span
            key={idx}
            className="w-1.5 rounded-full transition-all duration-75"
            style={{
              height: `${px}px`,
              backgroundColor: lvl > 0.35 ? "var(--color-accent)" : "var(--color-primary)",
            }}
          />
        );
      })}
    </div>
  );
};
