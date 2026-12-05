import { apiGet, toastError } from '../../api/client';
import type { ActivityDetail, Venue, Organizer, AgendaItem, Contact } from '../../types/api';
export const SIGNUP_STATE_TEXT: Record<string, string> = {
  pending_review: '待审核',
  confirmed: '已确认',
  waitlisted: '候补',
  checked_in: '已签到',
  cancelled: '已取消',
  rejected: '未通过',
};

export interface ActivityDetailVM {
  id: string;
  title: string;
  summary: string;
  cover: string;
  status: string;
  startsAt: string;
  endsAt: string;
  deadline: string;
  state: string;
  stateText: string;
  capacity: number;
  seats: number;
  fee: number;
  canSignup: boolean;
  tags: string[];
  requirements: string[];
  venueName: string;
  venueAddress: string;
  organizerName: string;
  agendaText: string[];
  contactText: string;
}

export function buildActivityDetailVM(detail: ActivityDetail): ActivityDetailVM {
  const venue: Venue = detail.venue;
  const organizer: Organizer = detail.organizer;
  const agenda: AgendaItem[] = detail.agenda ?? [];
  const contact: Contact | null = detail.contact ?? null;
  return {
    id: detail.id,
    title: detail.title,
    summary: detail.summary ?? '',
    cover: detail.cover_url ?? '',
    status: detail.status,
    startsAt: detail.starts_at,
    endsAt: detail.ends_at,
    deadline: detail.signup_deadline,
    state: detail.signup_state,
    stateText: SIGNUP_STATE_TEXT[detail.signup_state] ?? detail.signup_state,
    capacity: detail.capacity,
    seats: detail.remaining_seats,
    fee: detail.fee_fen,
    canSignup: detail.can_signup,
    tags: detail.tags,
    requirements: detail.requirements ?? [],
    venueName: venue.name,
    venueAddress: venue.address,
    organizerName: organizer.name,
    agendaText: agenda.map((item: AgendaItem) => `${item.at} ${item.title}`),
    contactText: contact ? `${contact.staff_name} ${contact.qr_url}` : '报名后由管家联系',
  };
}

Page({
  data: { vm: null as ActivityDetailVM | null, error: '' },
  async onLoad(query: Record<string, string>) {
    try {
      const res: ActivityDetail = await apiGet<ActivityDetail>(`/api/mini/activities/${query.id}`);
      this.setData({ vm: buildActivityDetailVM(res) });
    } catch (err) {
      toastError(err);
      this.setData({ error: (err as Error).message });
    }
  },
});
