"use client";

import React, { useState, useEffect } from "react";
import { Mic, MicOff, Send, Sparkles, Volume2 } from "lucide-react";
import { AudioVisualizer } from "./AudioVisualizer";

interface VoiceInputPanelProps {
  onProcess: (text: string) => void;
  isLoading: boolean;
}

export const VoiceInputPanel: React.FC<VoiceInputPanelProps> = ({ onProcess, isLoading }) => {
  const [inputText, setInputText] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [recognitionInstance, setRecognitionInstance] = useState<any>(null);

  // Setup Web Speech API for Hindi & English recognition
  useEffect(() => {
    if (typeof window !== "undefined") {
      const SpeechRecognition =
        (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

      if (SpeechRecognition) {
        const recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = "hi-IN";

        recognition.onresult = (event: any) => {
          let currentTranscript = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            currentTranscript += event.results[i][0].transcript;
          }
          if (currentTranscript.trim()) {
            setInputText(currentTranscript);
          }
        };

        recognition.onerror = () => {
          setIsListening(false);
        };

        recognition.onend = () => {
          setIsListening(false);
        };

        setRecognitionInstance(recognition);
      }
    }
  }, []);

  const toggleVoice = () => {
    if (!recognitionInstance) {
      alert("Speech recognition is not natively supported in this browser. Please type your command.");
      return;
    }

    if (isListening) {
      recognitionInstance.stop();
      setIsListening(false);
    } else {
      try {
        recognitionInstance.start();
        setIsListening(true);
      } catch (e) {
        setIsListening(false);
      }
    }
  };

  const handlePreset = (presetText: string) => {
    setInputText(presetText);
    onProcess(presetText);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim()) return;
    if (isListening && recognitionInstance) {
      recognitionInstance.stop();
      setIsListening(false);
    }
    onProcess(inputText);
  };

  return (
    <div className="glass-panel rounded-2xl p-6 shadow-2xl relative overflow-hidden">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
          <h2 className="text-sm font-semibold tracking-wider uppercase text-emerald-400">
            Acoustic & Semantic Ingestion
          </h2>
        </div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-slate-800/80 text-slate-400 border border-slate-700">
          Wispr Flow & Indic Code-Mix Ready
        </span>
      </div>

      <AudioVisualizer isListening={isListening} />

      <form onSubmit={handleSubmit} className="mt-4">
        <div className="relative">
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="Speak or dictate... e.g. 'Ramesh ko 50 bori cement 350 ke rate pe becha hai 5000 advance mila baki udhaar'"
            rows={3}
            className="w-full rounded-xl bg-slate-900/90 border border-slate-700/80 p-4 pr-24 text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500 text-sm resize-none transition-all"
          />

          <div className="absolute right-3 bottom-3 flex items-center gap-2">
            <button
              type="button"
              onClick={toggleVoice}
              className={`p-2.5 rounded-lg transition-all ${
                isListening
                  ? "bg-red-500/20 text-red-400 border border-red-500/50 animate-pulse"
                  : "bg-slate-800 text-slate-300 hover:bg-slate-700 hover:text-white"
              }`}
              title={isListening ? "Stop Listening" : "Start Voice Dictation"}
            >
              {isListening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
            </button>

            <button
              type="submit"
              disabled={isLoading || !inputText.trim()}
              className="p-2.5 rounded-lg bg-emerald-500 text-black font-medium hover:bg-emerald-400 transition-all disabled:opacity-40 disabled:cursor-not-allowed"
              title="Process Command"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>
      </form>

      {/* Spoken Benchmark Presets */}
      <div className="mt-4 pt-4 border-t border-slate-800/80">
        <div className="flex items-center gap-1.5 text-xs text-slate-400 mb-2">
          <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
          <span>Quick Indic Voice Benchmark Presets:</span>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() =>
              handlePreset(
                "Ramesh ko 50 bori cement 350 ke rate pe becha hai, 5000 advance mila baki udhaar"
              )
            }
            className="text-xs px-3 py-1.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 text-slate-300 border border-slate-700/60 transition-all text-left"
          >
            💬 "Ramesh ko 50 bori cement 350 rate, 5000 advance..."
          </button>
          <button
            onClick={() =>
              handlePreset(
                "Bijli ka meter 3 mahine se kharab hai excessive bill aa raha hai electricity department complaint karo"
              )
            }
            className="text-xs px-3 py-1.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 text-slate-300 border border-slate-700/60 transition-all text-left"
          >
            🏛️ "Bijli ka meter kharab hai excessive bill complaint..."
          </button>
        </div>
      </div>
    </div>
  );
};
