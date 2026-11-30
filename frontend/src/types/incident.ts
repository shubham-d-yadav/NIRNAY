export interface PlaybookStep {
  step_number: number;
  title: string;
  title_hi: string;
  title_hinglish?: string;
  title_mr?: string;
  title_bn?: string;
  title_ta?: string;
  title_gu?: string;
  instruction: string;
  instruction_hi: string;
  instruction_hinglish?: string;
  instruction_mr?: string;
  instruction_bn?: string;
  instruction_ta?: string;
  instruction_gu?: string;
  spoken?: string;
  spoken_hi?: string;
  spoken_hinglish?: string;
  spoken_mr?: string;
  spoken_bn?: string;
  spoken_ta?: string;
  spoken_gu?: string;
  description?: string;
  safety_warning?: string;
  safety_warning_hi?: string;
  safety_warning_hinglish?: string;
  safety_warning_mr?: string;
  safety_warning_bn?: string;
  safety_warning_ta?: string;
  safety_warning_gu?: string;
  warning_note?: string;
  source_info: string;
  stuck_alternative: string;
  stuck_alternative_hi: string;
  stuck_alternative_hinglish?: string;
  stuck_alternative_mr?: string;
  stuck_alternative_bn?: string;
  stuck_alternative_ta?: string;
  stuck_alternative_gu?: string;
  action_type: string;
  call_label?: string;
  call_number?: string;
  official_helpline?: string;
  portal_url?: string;
}

export interface SourceReference {
  name: string;
  url: string;
  last_verified: string;
  description: string;
  is_official_gov: boolean;
}

export interface TimelineEvent {
  timestamp_formatted: string;
  description: string;
  description_hi: string;
  description_hinglish?: string;
  description_mr?: string;
  description_bn?: string;
  description_ta?: string;
  description_gu?: string;
  step_number?: number;
}

export interface GuidanceResponse {
  message: string;
  message_hi: string;
  message_hinglish?: string;
  message_mr?: string;
  message_bn?: string;
  message_ta?: string;
  message_gu?: string;
  spoken_message: string;
  incident_id: string;
  incident_type:
    | "financial_fraud"
    | "lost_phone"
    | "road_accident"
    | "device_lockout"
    | "cyber_harassment"
    | "lost_documents"
    | "medical_emergency"
    | "general_guidance"
    | "unknown";
  urgency: "emergency" | "urgent" | "normal" | "unclear";
  detected_language: string;
  confirmed_facts: Record<string, any>;
  uncertain_facts: Record<string, any>;
  question?: string;
  question_hi?: string;
  question_hinglish?: string;
  question_mr?: string;
  question_bn?: string;
  question_ta?: string;
  question_gu?: string;
  next_action?: string;
  next_action_hi?: string;
  next_action_hinglish?: string;
  next_action_mr?: string;
  next_action_bn?: string;
  next_action_ta?: string;
  next_action_gu?: string;
  clarification_needed?: boolean;
  clarification_options?: string[];
  clarification_options_localized?: Record<string, string[]>;
  source_references: SourceReference[];
  requires_confirmation: boolean;
  requires_emergency_escalation: boolean;
  intent_category?: string;
  emotional_tone?: string;
  temporal_state?: string;
  confidence?: number;
  speech_style?: string;
  speech_rate?: string;
  recommended_voice?: string;
  uncertain_segments?: Record<string, string>;
  previous_questions?: string[];
  corrections?: Record<string, string>[];
  validation_passed?: boolean;
  reviewed_by?: string | null;
  guidance_status_label?: string;
  current_step: number;
  total_steps: number;
  current_step_data?: PlaybookStep;
  completed_steps?: number[];
  playbook_steps: PlaybookStep[];
  timeline_events: TimelineEvent[];
  photos: string[];
}

export interface EmergencyCallBriefing {
  emergency_type: string;
  required_service: string;
  confirmed_location: string;
  nearby_landmark: string;
  number_of_people_affected: string;
  known_injuries_or_hazards: string;
  incident_timing: string;
  callback_number: string;
  missing_information: string[];
  prepared_briefing_text: string;
  prepared_briefing_text_hi: string;
  dial_target: string;
}

export interface DocumentDraft {
  document_type: string;
  title: string;
  title_hi: string;
  watermark: string;
  recipient: string;
  subject: string;
  body: string;
  confirmed_data_used: Record<string, any>;
  placeholders_remaining: string[];
}
