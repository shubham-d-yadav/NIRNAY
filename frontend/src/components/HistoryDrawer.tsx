"use client";

import React from "react";
import { X, Trash2, Clock, ArrowRight, Shield } from "lucide-react";

interface HistoryDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  incidents: any[];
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
    <div className="fixed inset-0 z-50 bg-charcoal-950/60 backdrop-blur-xs flex justify-end">
      <div className="bg-white border-l border-[#E6E4DF] w-full max-w-md h-full flex flex-col p-6 shadow-2xl animate-in slide-in-from-right duration-200">
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-gray-200">
          <div className="flex items-center gap-2 text-charcoal-950">
            <Clock className="w-5 h-5 text-gray-600" />
            <h3 className="font-bold text-base">Incident History</h3>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-gray-500 hover:text-charcoal-900 hover:bg-gray-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* List of Incidents */}
        <div className="flex-1 overflow-y-auto py-4 space-y-3">
          {incidents.length === 0 ? (
            <div className="text-center py-12 text-gray-500 text-xs">
              <Clock className="w-8 h-8 mx-auto mb-2 text-gray-400 stroke-[1.5]" />
              <p className="font-medium">No previous incidents recorded.</p>
              <p className="text-[11px] text-gray-400 mt-1">
                Your incident timelines are securely stored in your local session.
              </p>
            </div>
          ) : (
            incidents.map((inc) => (
              <div
                key={inc.incident_id}
                className="p-3.5 rounded-xl border border-gray-200 bg-[#FAF9F6] hover:border-burnt-500/30 transition-all text-xs"
              >
                <div className="flex items-start justify-between gap-2 mb-1.5">
                  <span className="font-bold uppercase tracking-wider text-[10px] text-burnt-600">
                    {inc.incident_type?.replace("_", " ")}
                  </span>
                  <span className="text-[10px] text-gray-400 font-mono">
                    {new Date(inc.created_at).toLocaleDateString()}
                  </span>
                </div>

                <p className="font-medium text-charcoal-900 line-clamp-2 mb-2">
                  "{inc.original_transcript}"
                </p>

                <div className="flex items-center justify-between pt-2 border-t border-gray-200">
                  <span className="text-[11px] text-gray-500 font-medium">
                    {inc.completed_steps?.length || 0} steps completed
                  </span>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => onDeleteIncident(inc.incident_id)}
                      className="p-1 text-gray-400 hover:text-red-600 transition-colors"
                      title="Delete record"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => {
                        onSelectIncident(inc.incident_id);
                        onClose();
                      }}
                      className="text-burnt-600 hover:text-burnt-700 font-bold text-[11px] flex items-center gap-0.5"
                    >
                      <span>Resume</span>
                      <ArrowRight className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Clear All Footer */}
        {incidents.length > 0 && (
          <div className="pt-4 border-t border-gray-200">
            <button
              onClick={onClearAll}
              className="w-full py-2.5 rounded-xl border border-red-200 bg-red-50 hover:bg-red-100 text-red-700 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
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
