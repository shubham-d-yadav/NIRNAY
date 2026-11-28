"use client";

import React, { useState, useEffect, useRef } from "react";
import { Mic, MicOff, Send, AlertCircle, Edit3 } from "lucide-react";

interface VoiceInputBarProps {
  onProcess: (text: string) => void;
  isLoading: boolean;
  selectedLang: string;
  placeholder?: string;
}

export const VoiceInputBar: React.FC<VoiceInputBarProps> = ({
  onProcess,
  isLoading,
  selectedLang,
  placeholder = "Tell us what happened. You can speak in Hindi, English, Marathi, Tamil, or Bengali...",
}) => {
  const [transcript, setTranscript] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [recognition, setRecognition] = useState<any>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const animRef = useRef<number | null>(null);

  // Initialize Web Speech Recognition
  useEffect(() => {
    if (typeof window !== "undefined") {
      const SpeechRecognition =
        (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

      if (SpeechRecognition) {
        const recog = new SpeechRecognition();
        recog.continuous = true;
        recog.interimResults = true;
        recog.lang = selectedLang;

        recog.onresult = (event: any) => {
          let current = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            current += event.results[i][0].transcript;
          }
          if (current.trim()) {
            setTranscript(current);
            setErrorMessage(null);
          }
        };

        recog.onerror = (e: any) => {
          setIsListening(false);
          if (e.error === "not-allowed") {
            setErrorMessage("Microphone permission denied. Please allow microphone access or type instead.");
          } else if (e.error === "no-speech") {
            setErrorMessage("No speech detected. Please tap the mic and try speaking again or type your situation.");
          } else {
            setErrorMessage("I couldn't recognise that clearly. Please repeat the unclear part or type it instead.");
          }
        };

        recog.onend = () => {
          setIsListening(false);
        };

        setRecognition(recog);
      }
    }
  }, [selectedLang]);

  // Waveform render loop
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let phase = 0;
    const barCount = 28;

    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const width = canvas.width;
      const height = canvas.height;
      const barWidth = width / barCount - 2;

      for (let i = 0; i < barCount; i++) {
        let barHeight = 3;
        if (isListening) {
          const wave = Math.sin(phase + i * 0.4) * Math.cos(phase * 0.6 + i * 0.3);
          barHeight = Math.max(4, Math.abs(wave) * (height * 0.8));
        }

        const x = i * (barWidth + 2);
        const y = (height - barHeight) / 2;

        ctx.fillStyle = isListening ? "#D9531E" : "#D1CFCA";
        ctx.beginPath();
        ctx.roundRect(x, y, barWidth, barHeight, 2);
        ctx.fill();
      }

      phase += 0.14;
      animRef.current = requestAnimationFrame(render);
    };

    render();
    return () => {
      if (animRef.current) cancelAnimationFrame(animRef.current);
    };
  }, [isListening]);

  const toggleMic = () => {
    if (!recognition) {
      setErrorMessage("Speech recognition is not supported in this browser. Please type your situation below.");
      return;
    }

    if (isListening) {
      recognition.stop();
      setIsListening(false);
    } else {
      setErrorMessage(null);
      try {
        recognition.lang = selectedLang;
        recognition.start();
        setIsListening(true);
      } catch (err) {
        setIsListening(false);
      }
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!transcript.trim()) return;
    if (isListening && recognition) {
      recognition.stop();
      setIsListening(false);
    }
    onProcess(transcript);
  };

  return (
    <div className="w-full">
      {/* Listening Waveform Bar */}
      {isListening && (
        <div className="flex flex-col items-center justify-center py-2 mb-2 animate-in fade-in duration-150">
          <canvas ref={canvasRef} width={240} height={32} className="h-8" />
          <span className="text-xs text-burnt-600 font-semibold tracking-wide mt-1 animate-pulse">
            Listening in {selectedLang}... Speak naturally
          </span>
        </div>
      )}

      {/* Input Box & Action Controls */}
      <form onSubmit={handleSubmit} className="relative">
        <div className="nirnay-card rounded-2xl p-2.5 sm:p-3 focus-within:ring-2 focus-within:ring-burnt-500/30 focus-within:border-burnt-500 transition-all">
          <div className="flex items-center gap-2 mb-1.5 px-2">
            <Edit3 className="w-3.5 h-3.5 text-gray-400" />
            <span className="text-[11px] font-semibold text-gray-500 uppercase tracking-wider">
              {isListening ? "Transcribing Speech (Editable)" : "Speech Transcript / Text Input"}
            </span>
          </div>

          <textarea
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
            placeholder={placeholder}
            rows={3}
            className="w-full text-sm text-charcoal-950 placeholder-gray-400 bg-transparent resize-none focus:outline-none p-2 leading-relaxed"
          />

          <div className="flex items-center justify-between pt-2 border-t border-[#F0EFEA] px-1">
            <span className="text-[11px] text-gray-500">
              {transcript.trim().length > 0 ? `${transcript.trim().split(/\s+/).length} words` : "Speak or type to begin"}
            </span>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={toggleMic}
                className={`flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                  isListening
                    ? "bg-burnt-600 text-white shadow-md animate-pulse"
                    : "bg-[#EFECE6] text-charcoal-900 hover:bg-[#E5E2DA]"
                }`}
                title={isListening ? "Stop listening" : "Tap to speak"}
              >
                {isListening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4 text-burnt-600" />}
                <span>{isListening ? "Listening..." : "Tap to Speak"}</span>
              </button>

              <button
                type="submit"
                disabled={isLoading || !transcript.trim()}
                className="px-4 py-2 rounded-xl bg-charcoal-950 hover:bg-charcoal-900 text-white text-xs font-bold flex items-center gap-1.5 shadow transition-all disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <Send className="w-3.5 h-3.5" />
                <span>Submit</span>
              </button>
            </div>
          </div>
        </div>
      </form>

      {/* Recovery / Error Notice */}
      {errorMessage && (
        <div className="mt-2.5 p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900 flex items-start gap-2">
          <AlertCircle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold">{errorMessage}</p>
            <p className="text-[11px] text-amber-800 mt-0.5">
              Tip: You can edit any unclear words directly in the box above before submitting.
            </p>
          </div>
        </div>
      )}
    </div>
  );
};
