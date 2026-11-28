export interface PlaybookStep {
  step_number: number;
  title: string;
  description: string;
  action_type: string;
  official_helpline?: string;
  portal_url?: string;
  warning_note?: string;
}

export interface SourceReference {
  name: string;
  url: string;
  last_verified: string;
  description: string;
  is_official_gov: boolean;
}

export interface GuidanceResponse {
  message: string;
  spoken_message: string;
  incident_id: string;
  incident_type: "financial_fraud" | "lost_phone" | "road_accident" | "general_guidance" | "unknown";
  urgency: "emergency" | "urgent" | "normal" | "unclear";
  confirmed_facts: Record<string, any>;
  uncertain_facts: Record<string, any>;
  question?: string;
  next_action?: string;
  source_references: SourceReference[];
  requires_confirmation: boolean;
  requires_emergency_escalation: boolean;
  current_step: number;
  total_steps: number;
  completed_steps?: number[];
  playbook_steps: PlaybookStep[];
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
  dial_target: string;
}

export interface DocumentDraft {
  document_type: string;
  title: string;
  watermark: string;
  recipient: string;
  subject: string;
  body: string;
  confirmed_data_used: Record<string, any>;
  placeholders_remaining: string[];
}
