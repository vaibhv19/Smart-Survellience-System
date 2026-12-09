export type RuleType = 'RESTRICTED_AREA' | 'NO_PARKING' | 'HELMET_VIOLATION';

export type Severity = 'LOW' | 'MEDIUM' | 'HIGH';

export type ReviewStatus =
  | 'PENDING_REVIEW'
  | 'CONFIRMED'
  | 'DISMISSED'
  | 'UNDER_INVESTIGATION';

export type ClipStatus = 'PENDING' | 'READY' | 'FAILED';

export interface Resolution {
  width: number;
  height: number;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface UserProfile {
  user_id: string;
  username: string;
  full_name: string;
  role: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in_seconds: number;
  user: UserProfile;
}

export interface CameraOut {
  camera_id: string;
  display_name: string;
  source_type: string;
  source_uri: string;
  native_fps: number;
  resolution: Resolution;
  is_active: boolean;
}

export interface ViolationSummary {
  violation_id: string;
  camera_id: string;
  camera_name: string;
  rule_type: RuleType;
  severity: Severity;
  review_status: ReviewStatus;
  confidence_score: number;
  trigger_timestamp: string;
  keyframe_url: string;
  clip_status: ClipStatus;
}

export interface ViolationListResponse {
  total_count: number;
  page: number;
  limit: number;
  items: ViolationSummary[];
}

export interface ClipMetadata {
  duration_seconds: number;
  codec: string;
  resolution: Resolution;
  start_pts_ms: number;
  end_pts_ms: number;
}

export interface EvidenceOut {
  evidence_id: string;
  keyframe_url: string;
  clip_url: string | null;
  clip_status: ClipStatus;
  duration_seconds: number | null;
  clip_metadata: ClipMetadata | null;
}

export interface AuditLogOut {
  log_id: number;
  violation_id: string;
  user_id: string;
  reviewer_username: string | null;
  previous_status: ReviewStatus | string;
  new_status: ReviewStatus | string;
  review_notes: string;
  action_timestamp: string;
}

export interface SpatialContext {
  zone_id: string;
  trigger_point_normalized?: [number, number];
  bounding_box_normalized: [number, number, number, number];
}

export interface BehaviorMetadata {
  dwell_time_seconds: number;
  associated_class?: string;
  associated_track_ids?: number[];
  notes: string;
}

export interface ViolationDetail {
  violation_id: string;
  camera_id: string;
  camera_name: string;
  rule_id: string;
  rule_type: RuleType;
  severity: Severity;
  review_status: ReviewStatus;
  primary_track_id: number;
  trigger_frame_index: number;
  confidence_score: number;
  trigger_pts_ms: number;
  created_at: string;
  spatial_context: SpatialContext;
  behavior_metadata: BehaviorMetadata;
  evidence: EvidenceOut | null;
  audit_history: AuditLogOut[];
}

export interface ReviewRequest {
  review_status: Exclude<ReviewStatus, 'PENDING_REVIEW'>;
  review_notes: string;
}

export interface StatisticsOverview {
  total_violations_recorded: number;
  pending_review_count: number;
  confirmed_count: number;
  dismissed_count: number;
  under_investigation_count: number;
  violations_by_rule_type: Record<string, number>;
  violations_by_camera: Record<string, number>;
}

export interface NewIncidentData {
  violation_id: string;
  camera_id: string;
  camera_name: string;
  rule_type: RuleType;
  severity: Severity;
  review_status: ReviewStatus;
  trigger_timestamp: string;
  keyframe_url: string;
  clip_status: ClipStatus;
}

export interface ClipReadyData {
  violation_id: string;
  clip_url: string;
  clip_status: ClipStatus;
  duration_seconds: number;
}

export type WsAlertMessage =
  | {
      event_type: 'NEW_INCIDENT';
      timestamp: string;
      data: NewIncidentData;
    }
  | {
      event_type: 'CLIP_READY';
      timestamp: string;
      data: ClipReadyData;
    };

export interface ApiErrorEnvelope {
  error_code: string;
  message: string;
  timestamp: string;
}

export interface ViolationFilters {
  rule_type: RuleType | 'ALL';
  review_status: ReviewStatus | 'ALL';
  camera_id: string;
  page: number;
  limit: number;
}
