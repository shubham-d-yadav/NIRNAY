"use client";

import React, { useState } from "react";
import { X, Copy, Check, FileCheck, AlertCircle } from "lucide-react";
import { DocumentDraft } from "@/types/incident";

interface DocumentDraftModalProps {
  draft: DocumentDraft | null;
  isOpen: boolean;
  onClose: () => void;
}

export const DocumentDraftModal: React.FC<DocumentDraftModalProps> = ({
  draft,
  isOpen,
  onClose,
}) => {
  const [copied, setCopied] = useState(false);
  const [editableBody, setEditableBody] = useState("");

  React.useEffect(() => {
    if (draft) {
      setEditableBody(draft.body);
    }
  }, [draft]);

  if (!isOpen || !draft) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(editableBody);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 bg-charcoal-950/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white border border-[#E6E4DF] rounded-2xl max-w-2xl w-full p-6 shadow-2xl relative text-charcoal-900 flex flex-col max-h-[85vh]">
        {/* Header */}
        <div className="flex items-start justify-between pb-3 border-b border-gray-200">
          <div>
            <div className="inline-block px-2 py-0.5 rounded text-[10px] font-bold tracking-wider uppercase bg-amber-100 text-amber-800 border border-amber-300 mb-1">
              {draft.watermark}
            </div>
            <h3 className="font-bold text-base text-charcoal-950">{draft.title}</h3>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-gray-500 hover:text-charcoal-900 hover:bg-gray-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Warning Callout */}
        <div className="my-3 p-2.5 rounded-xl bg-gray-50 border border-gray-200 text-xs text-gray-600 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-gray-500 shrink-0" />
          <span>
            NIRNAY does not submit documents on your behalf. Review, fill remaining bracketed placeholders, and sign before submission.
          </span>
        </div>

        {/* Editable Draft Body */}
        <div className="flex-1 overflow-y-auto mb-4">
          <textarea
            value={editableBody}
            onChange={(e) => setEditableBody(e.target.value)}
            rows={14}
            className="w-full text-xs font-mono p-4 rounded-xl border border-gray-300 bg-[#FAF9F6] text-charcoal-900 focus:outline-none focus:ring-1 focus:ring-burnt-500 leading-relaxed resize-y"
          />
        </div>

        {/* Footer Actions */}
        <div className="flex items-center justify-between pt-2 border-t border-gray-200">
          <span className="text-[11px] text-gray-500">
            {draft.placeholders_remaining.length > 0
              ? `Remaining details needed: ${draft.placeholders_remaining.join(", ")}`
              : "All required fields filled"}
          </span>

          <button
            onClick={handleCopy}
            className="px-5 py-2 rounded-xl bg-charcoal-900 hover:bg-charcoal-800 text-white text-xs font-semibold flex items-center gap-1.5 shadow transition-all active:scale-95"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
            <span>{copied ? "Copied to Clipboard" : "Copy Letter Text"}</span>
          </button>
        </div>
      </div>
    </div>
  );
};
