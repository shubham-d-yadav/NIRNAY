"use client";

import React, { useState } from "react";
import { X, Copy, Check, PhoneCall, AlertTriangle } from "lucide-react";
import { EmergencyCallBriefing } from "@/types/incident";

interface EmergencyBriefingModalProps {
  briefing: EmergencyCallBriefing | null;
  isOpen: boolean;
  onClose: () => void;
}

export const EmergencyBriefingModal: React.FC<EmergencyBriefingModalProps> = ({
  briefing,
  isOpen,
  onClose,
}) => {
  const [copied, setCopied] = useState(false);
  const [editableScript, setEditableScript] = useState("");

  React.useEffect(() => {
    if (briefing) {
      setEditableScript(briefing.prepared_briefing_text);
    }
  }, [briefing]);

  if (!isOpen || !briefing) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(editableScript);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 bg-charcoal-950/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white border border-[#E6E4DF] rounded-2xl max-w-lg w-full p-6 shadow-2xl relative text-charcoal-900 animate-in fade-in zoom-in-95 duration-150">
        <button
          onClick={onClose}
          className="absolute right-4 top-4 p-1.5 rounded-lg text-gray-500 hover:text-charcoal-900 hover:bg-gray-100 transition-colors"
        >
          <X className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-2 text-burnt-600 mb-2">
          <PhoneCall className="w-5 h-5" />
          <h3 className="font-bold text-base text-charcoal-950">
            Emergency Call Briefing (Dial 112)
          </h3>
        </div>
        <p className="text-xs text-gray-600 mb-4">
          Read this factual statement directly to the emergency operator under high pressure.
        </p>

        {/* Editable Calling Script */}
        <div className="mb-4">
          <label className="text-[11px] font-bold text-gray-700 uppercase tracking-wider block mb-1.5">
            Spoken Operator Script (Editable)
          </label>
          <textarea
            value={editableScript}
            onChange={(e) => setEditableScript(e.target.value)}
            rows={4}
            className="w-full text-xs font-mono p-3 rounded-xl border border-gray-300 bg-[#FAF9F6] text-charcoal-950 focus:outline-none focus:ring-1 focus:ring-burnt-500 resize-none leading-relaxed"
          />
        </div>

        {/* Factual Information Checklist */}
        <div className="space-y-1.5 text-xs bg-gray-50 p-3 rounded-xl border border-gray-200 mb-5">
          <div className="flex justify-between">
            <span className="text-gray-500">Emergency Type:</span>
            <span className="font-semibold text-charcoal-900">{briefing.emergency_type}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Service Required:</span>
            <span className="font-semibold text-charcoal-900">{briefing.required_service}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Confirmed Location:</span>
            <span className="font-semibold text-charcoal-900">{briefing.confirmed_location}</span>
          </div>
          {briefing.missing_information.length > 0 && (
            <div className="pt-2 border-t border-gray-200">
              <span className="text-[11px] text-amber-600 flex items-center gap-1 font-medium">
                <AlertTriangle className="w-3.5 h-3.5" />
                Missing: {briefing.missing_information.join(", ")}
              </span>
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-3">
          <button
            onClick={handleCopy}
            className="flex-1 py-2.5 rounded-xl border border-gray-300 bg-white hover:bg-gray-50 text-charcoal-900 text-xs font-semibold flex items-center justify-center gap-1.5 transition-all shadow-2xs"
          >
            {copied ? <Check className="w-4 h-4 text-emerald-600" /> : <Copy className="w-4 h-4" />}
            <span>{copied ? "Copied" : "Copy Script"}</span>
          </button>
          <a
            href="tel:112"
            className="flex-1 py-2.5 rounded-xl bg-burnt-600 hover:bg-burnt-700 text-white text-xs font-bold flex items-center justify-center gap-1.5 shadow transition-all active:scale-95 text-center"
          >
            <PhoneCall className="w-4 h-4" />
            <span>Open Dialler (112)</span>
          </a>
        </div>
      </div>
    </div>
  );
};
