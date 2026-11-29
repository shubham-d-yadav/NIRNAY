"use client";

import React, { useRef } from "react";
import { Camera, Edit2, FileText, Trash2, CheckCircle2 } from "lucide-react";
import type { GuidanceResponse, TimelineEvent } from "@/types/incident";

export interface IncidentTimelineProps {
  incident: GuidanceResponse;
  getEventText: (evt: TimelineEvent) => string;
  onUploadPhoto: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onOpenEditFacts: () => void;
  onCreateDraft: () => void;
  onDeleteRecord: () => void;
  labels: {
    recordTitle: string;
    addPhoto: string;
    edit: string;
    createDraft: string;
    deleteRecord: string;
    emptyTimeline: string;
    photosLabel: string;
  };
}

/**
 * IncidentTimeline — Chronological audit record of user-reported facts,
 * completed actions, evidence photos, and official complaint drafts.
 */
export const IncidentTimeline: React.FC<IncidentTimelineProps> = ({
  incident,
  getEventText,
  onUploadPhoto,
  onOpenEditFacts,
  onCreateDraft,
  onDeleteRecord,
  labels,
}) => {
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  return (
    <div className="p-5 sm:p-6 flex-1 flex flex-col justify-between gap-5">
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-[#202522]">{labels.recordTitle}</h2>
          <span className="inline-flex items-center gap-1 text-xs font-semibold text-[#27845A] bg-[#EBF6F0] px-2.5 py-1 rounded-full border border-[#27845A]/25">
            <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{incident.timeline_events?.length || 0}</span>
          </span>
        </div>

        <div className="space-y-2.5">
          {incident.timeline_events && incident.timeline_events.length > 0 ? (
            incident.timeline_events.map((evt, idx) => (
              <div
                key={idx}
                className="p-3 rounded-xl border border-[#DDD8CE] bg-[#F7F5F0]/75 flex items-start gap-3"
              >
                <span className="font-medium text-xs text-[#737B78] whitespace-nowrap mt-0.5">
                  {evt.timestamp_formatted}
                </span>
                <span className="text-sm text-[#202522] leading-snug">
                  {getEventText(evt)}
                </span>
              </div>
            ))
          ) : (
            <div className="p-4 rounded-xl border border-[#DDD8CE] text-sm text-[#737B78] text-center">
              {labels.emptyTimeline}
            </div>
          )}
        </div>

        {incident.photos && incident.photos.length > 0 && (
          <div className="space-y-2">
            <span className="text-xs font-semibold text-[#737B78] block">
              {labels.photosLabel}
            </span>
            <div className="flex gap-2 overflow-x-auto pb-1">
              {incident.photos.map((_, i) => (
                <div
                  key={i}
                  className="w-16 h-16 rounded-xl border border-[#DDD8CE] bg-[#E6F0ED] flex items-center justify-center shrink-0 text-xs text-[#145B57] font-semibold"
                >
                  Photo {i + 1}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="space-y-2.5 pt-4 border-t border-[#DDD8CE]">
        <div className="grid grid-cols-2 gap-2">
          <input
            type="file"
            accept="image/*"
            ref={fileInputRef}
            className="hidden"
            onChange={onUploadPhoto}
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="min-h-[42px] py-2 px-3 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#F7F5F0] text-[#202522] text-xs font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <Camera className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
            <span>{labels.addPhoto}</span>
          </button>

          <button
            type="button"
            onClick={onOpenEditFacts}
            className="min-h-[42px] py-2 px-3 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#F7F5F0] text-[#202522] text-xs font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <Edit2 className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
            <span>{labels.edit}</span>
          </button>
        </div>

        <button
          type="button"
          onClick={onCreateDraft}
          className="w-full min-h-[44px] py-2.5 px-4 rounded-xl bg-[#145B57] hover:bg-[#0F4744] text-white font-semibold text-sm inline-flex items-center justify-center gap-2 transition-colors"
        >
          <FileText className="w-4 h-4" aria-hidden="true" />
          <span>{labels.createDraft}</span>
        </button>

        <button
          type="button"
          onClick={onDeleteRecord}
          className="w-full min-h-[42px] py-2 px-4 rounded-xl border border-[#C83E3E]/30 bg-[#FDF0F0]/70 hover:bg-[#FDF0F0] text-[#C83E3E] font-semibold text-xs inline-flex items-center justify-center gap-1.5 transition-colors"
        >
          <Trash2 className="w-3.5 h-3.5" aria-hidden="true" />
          <span>{labels.deleteRecord}</span>
        </button>
      </div>
    </div>
  );
};
