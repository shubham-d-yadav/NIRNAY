"use client";

import React from "react";
import { X, Trash2, Clock, ArrowRight } from "lucide-react";

interface HistoryDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  incidents: Array<{
    incident_id: string;
    incident_type: string;
    created_at: string;
    original_transcript: string;
    completed_steps?: number[];
  }>;
  onSelectIncident: (id: string) => void;
  onDeleteIncident: (id: string) => void;
  onClearAll: () => void;
}

export const HistoryDrawer: React.FC<HistoryDrawerProps> = ({
  isOpen,
  onClose,
  incidents,
  onSelectIncident,
  onDeleteIncident,
  onClearAll,
}) => {
  if (!isOpen) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Incident History"
      className="fixed inset-0 z-50 bg-[#202522]/55 flex justify-end"
    >
      <div className="bg-white border-l border-[#DDD8CE] w-full max-w-md h-full flex flex-col p-5 sm:p-6 shadow-xl">
        <div className="flex items-center justify-between pb-4 border-b border-[#DDD8CE]">
          <div className="flex items-center gap-2 text-[#145B57]">
            <Clock className="w-5 h-5" aria-hidden="true" />
            <h3 className="font-bold text-base">Incident History</h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close history"
            className="p-1.5 rounded-lg text-[#737B78] hover:text-[#202522] hover:bg-[#F7F5F0]"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto py-4 space-y-3">
          {incidents.length === 0 ? (
            <div className="text-center py-12 text-[#737B78] text-sm">
              <Clock className="w-8 h-8 mx-auto mb-2 text-[#737B78]/60" />
              <p className="font-medium text-[#202522]">No previous incidents recorded.</p>
              <p className="text-xs text-[#737B78] mt-1">
                Your saved records appear here during this session.
              </p>
            </div>
          ) : (
            incidents.map((inc) => (
              <div
                key={inc.incident_id}
                className="p-3.5 rounded-xl border border-[#DDD8CE] bg-[#F7F5F0]/70 hover:border-[#145B57]/40 transition-colors text-xs"
              >
                <div className="flex items-start justify-between gap-2 mb-1.5">
                  <span className="font-semibold uppercase tracking-wide text-[11px] text-[#145B57]">
                    {inc.incident_type?.replace("_", " ")}
                  </span>
                  <span className="text-[11px] text-[#737B78]">
                    {inc.created_at ? new Date(inc.created_at).toLocaleDateString() : ""}
                  </span>
                </div>

                <p className="font-medium text-[#202522] line-clamp-2 mb-2 text-sm">
                  &ldquo;{inc.original_transcript}&rdquo;
                </p>

                <div className="flex items-center justify-between pt-2 border-t border-[#DDD8CE]">
                  <span className="text-xs text-[#737B78]">
                    {inc.completed_steps?.length || 0} steps completed
                  </span>

                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => onDeleteIncident(inc.incident_id)}
                      className="p-1.5 text-[#737B78] hover:text-[#C83E3E]"
                      title="Delete record"
                      aria-label="Delete record"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        onSelectIncident(inc.incident_id);
                        onClose();
                      }}
                      className="text-[#D97745] hover:text-[#C26334] font-semibold text-xs inline-flex items-center gap-0.5"
                    >
                      <span>Resume</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {incidents.length > 0 && (
          <div className="pt-4 border-t border-[#DDD8CE]">
            <button
              type="button"
              onClick={onClearAll}
              className="w-full min-h-[42px] py-2.5 rounded-xl border border-[#C83E3E]/30 bg-[#FDF0F0] hover:bg-[#FCE2E2] text-[#C83E3E] text-xs font-semibold inline-flex items-center justify-center gap-1.5"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Clear All Incident History</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
