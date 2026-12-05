/**
 * 小程序页面实际消费的响应类型（消费方模型）。
 *
 * 约定：非可选字段 = 页面渲染必需，契约 required 必须与此一致；
 * 字面量联合类型 = 页面已处理的枚举全集，契约 enum 必须与此一致。
 * 本文件是 contracts/mini/*.json 的消费方一侧，两侧同步由
 * tests/test_field_map.py 与 tools/contract_audit.py 校验。
 */

export type SignupState =
  | 'pending_review'
  | 'confirmed'
  | 'waitlisted'
  | 'checked_in'
  | 'cancelled'
  | 'rejected';

export type ActivityStatus = 'draft' | 'published' | 'full' | 'finished' | 'cancelled';

export type DemandStatus = 'pending_review' | 'published' | 'matched' | 'closed' | 'rejected';

export type DemandVisibility = 'public' | 'members_only';

export type MyQuoteState = 'none' | 'submitted' | 'accepted' | 'rejected';

export type VerificationStatus = 'unverified' | 'pending' | 'verified' | 'rejected';

export type MessageRole = 'member' | 'butler';

export type MessageKind = 'text' | 'card' | 'system';

export type BannerTargetType = 'activity' | 'demand' | 'page' | 'none';

export type QuickEntryKey = 'activity' | 'demand' | 'publish' | 'verify' | 'butler';

export interface HomeBanner {
  id: string;
  title: string;
  image_url: string;
  target_type: BannerTargetType;
  target_id: string;
}

export interface QuickEntry {
  key: QuickEntryKey;
  title: string;
  icon_url: string;
  enabled: boolean;
}

export interface HomeStats {
  upcoming_activity_count: number;
  unread_message_count: number;
  pending_demand_count: number;
}

export interface Notice {
  id: string;
  title: string;
  published_at: string;
  pinned: boolean;
}

export interface UpcomingActivity {
  id: string;
  title: string;
  starts_at: string;
  venue_name: string;
  remaining_seats: number;
}

export interface HomeResponse {
  greeting: string;
  banners: HomeBanner[];
  quick_entries: QuickEntry[];
  stats: HomeStats;
  notices: Notice[];
  upcoming_activities?: UpcomingActivity[];
}

export interface ActivityDigest {
  id: string;
  title: string;
  cover_url?: string;
  starts_at: string;
  ends_at: string;
  status: ActivityStatus;
  signup_state: SignupState;
  venue_name: string;
  remaining_seats: number;
  fee_fen: number;
  tags?: string[];
}

export interface StatusOption {
  value: string;
  label: string;
}

export interface ActivityListResponse {
  items: ActivityDigest[];
  page: number;
  page_size: number;
  total: number;
  has_more: boolean;
  status_options: StatusOption[];
}

export interface Venue {
  name: string;
  address: string;
  lat?: number;
  lng?: number;
}

export interface Organizer {
  name: string;
  avatar_url?: string;
}

export interface AgendaItem {
  at: string;
  title: string;
}

export interface Contact {
  staff_name: string;
  qr_url: string;
}

export interface ActivityDetail {
  id: string;
  title: string;
  summary?: string;
  cover_url?: string;
  status: ActivityStatus;
  starts_at: string;
  ends_at: string;
  signup_deadline: string;
  signup_state: SignupState;
  capacity: number;
  remaining_seats: number;
  fee_fen: number;
  venue: Venue;
  organizer: Organizer;
  tags: string[];
  agenda?: AgendaItem[];
  contact?: Contact;
  can_signup: boolean;
  requirements?: string[];
}

export interface SignupAction {
  key: string;
  label: string;
  enabled: boolean;
}

export interface SignupResult {
  signup_id: string;
  activity_id: string;
  activity_title: string;
  signup_state: SignupState;
  signup_state_label: string;
  queue_position: number;
  checked_in_at: string | null;
  notice: string;
  actions: SignupAction[];
}

export interface DemandDigest {
  id: string;
  title: string;
  summary: string;
  budget_fen: number;
  status: DemandStatus;
  publisher_name: string;
  city?: string;
  tags?: string[];
  published_at?: string;
  quote_count: number;
}

export interface DemandCategory {
  key: string;
  label: string;
  enabled?: boolean;
}

export interface DemandSquareResponse {
  items: DemandDigest[];
  page: number;
  page_size: number;
  total: number;
  has_more: boolean;
  categories: DemandCategory[];
}

export interface BudgetRange {
  min_fen: number;
  max_fen: number;
}

export interface DemandPublisher {
  name: string;
  company: string;
  verified: boolean;
}

export interface DemandAttachment {
  name: string;
  url: string;
  size_kb?: number;
}

export interface DemandDetail {
  id: string;
  title: string;
  summary: string;
  budget_fen: number;
  budget_range: BudgetRange;
  status: DemandStatus;
  visibility: DemandVisibility;
  publisher: DemandPublisher;
  tags: string[];
  published_at: string;
  deadline_at: string;
  contact_visible: boolean;
  quote_count: number;
  my_quote_state: MyQuoteState;
  attachments?: DemandAttachment[];
}

export interface PublishCategory {
  key: string;
  label: string;
  enabled: boolean;
}

export interface BudgetRangeOption {
  key: string;
  label: string;
  min_fen: number;
  max_fen?: number;
}

export interface FormField {
  key: string;
  label: string;
  required: boolean;
  max_length: number;
}

export interface DemandPublishOptions {
  categories: PublishCategory[];
  budget_ranges: BudgetRangeOption[];
  deadline_max_days: number;
  fields: FormField[];
  draft_id?: string | null;
}

export interface DemandCreateResult {
  id: string;
  title: string;
  status: DemandStatus;
  created_at: string;
  next_action: string;
}

export interface VerificationField {
  key: string;
  label: string;
  filled: boolean;
}

export interface VerificationDocument {
  key: string;
  label: string;
  required: boolean;
  uploaded: boolean;
}

export interface VerificationInfo {
  status: VerificationStatus;
  status_label: string;
  required_fields: VerificationField[];
  documents: VerificationDocument[];
  submitted_at: string | null;
  reviewed_at: string | null;
  reject_reason: string | null;
  can_resubmit: boolean;
}

export interface CompanyProfile {
  name: string;
  industry: string;
  city: string;
  role: string;
}

export interface MemberStats {
  signup_count: number;
  demand_count: number;
  quote_count: number;
}

export interface MemberBadge {
  key: string;
  label: string;
}

export interface ProfileMe {
  member_id: string;
  nickname: string;
  avatar_url?: string;
  company: CompanyProfile;
  level?: string;
  level_label: string;
  verification_status: VerificationStatus;
  stats: MemberStats;
  badges?: MemberBadge[];
  joined_at: string;
}

export interface MyDemand {
  id: string;
  title: string;
  status: DemandStatus;
  visibility: DemandVisibility;
  quote_count: number;
  budget_fen: number;
  created_at: string;
}

export interface MyDemandsResponse {
  items: MyDemand[];
  page: number;
  page_size: number;
  total: number;
}

export interface MySignup {
  signup_id: string;
  activity_id: string;
  activity_title: string;
  signup_state: SignupState;
  starts_at: string;
  venue_name: string;
  checked_in_at: string | null;
}

export interface MySignupsResponse {
  items: MySignup[];
  page: number;
  page_size: number;
  total: number;
}

export interface ButlerCard {
  title: string;
  action_url: string;
}

export interface ButlerMessage {
  id: string;
  role: MessageRole;
  kind: MessageKind;
  text: string;
  created_at: string;
  card?: ButlerCard | null;
}

export interface ButlerChat {
  conversation_id: string;
  messages: ButlerMessage[];
  quick_replies: string[];
  has_more: boolean;
}
