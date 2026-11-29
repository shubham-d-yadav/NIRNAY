export interface PlaybookStep {
  step_number: number;
  title: string;
  title_hi: string;
  instruction: string;
  instruction_hi: string;
  description?: string;
  safety_warning?: string;
  safety_warning_hi?: string;
  warning_note?: string;
  source_info: string;
  stuck_alternative: string;
  stuck_alternative_hi: string;
  action_type: string;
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
  step_number?: number;
}

export interface GuidanceResponse {
  message: string;
  message_hi: string;
  spoken_message: string;
  incident_id: string;
  incident_type: "financial_fraud" | "lost_phone" | "road_accident" | "general_guidance" | "unknown";
  urgency: "emergency" | "urgent" | "normal" | "unclear";
  detected_language: string;
  confirmed_facts: Record<string, any>;
  uncertain_facts: Record<string, any>;
  question?: string;
  question_hi?: string;
  next_action?: string;
  next_action_hi?: string;
  source_references: SourceReference[];
  requires_confirmation: boolean;
  requires_emergency_escalation: boolean;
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
