"use client";

import React from "react";
import { AlertOctagon, PhoneCall, FileText } from "lucide-react";

interface EmergencyBannerProps {
  onOpenBriefing: () => void;
}

export const EmergencyBanner: React.FC<EmergencyBannerProps> = ({ onOpenBriefing }) => {
  return (
    <div className="w-full bg-[#FFF5F2] border-2 border-burnt-500/40 rounded-2xl p-4 md:p-5 shadow-sm text-charcoal-900">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="p-2 rounded-xl bg-burnt-500 text-white shrink-0 mt-0.5">
            <AlertOctagon className="w-5 h-5" />
          </div>
          <div>
            <h4 className="text-sm font-bold text-burnt-700 uppercase tracking-wide">
              Immediate Safety Priority
            </h4>
            <p className="text-xs md:text-sm font-semibold text-charcoal-950 mt-0.5">
              If someone is in immediate danger, call India's emergency number 112 now. Do not wait for this application.
            </p>
            <p className="text-[11px] text-gray-600 mt-1">
              NIRNAY does not automatically dispatch emergency vehicles. You initiate the call.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 self-stretch sm:self-auto shrink-0">
          <a
            href="tel:112"
            className="flex-1 sm:flex-initial inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-xl bg-burnt-600 hover:bg-burnt-700 text-white font-bold text-xs shadow transition-all active:scale-95"
          >
            <PhoneCall className="w-3.5 h-3.5" />
            <span>Dial 112</span>
          </a>
          <button
            onClick={onOpenBriefing}
            className="flex-1 sm:flex-initial inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl border border-burnt-500/30 bg-white hover:bg-burnt-50 text-burnt-700 font-semibold text-xs transition-all"
          >
            <FileText className="w-3.5 h-3.5" />
            <span>Call Briefing</span>
          </button>
        </div>
      </div>
    </div>
  );
};
