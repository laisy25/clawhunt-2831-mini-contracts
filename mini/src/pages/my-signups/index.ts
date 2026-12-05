import { apiGet, toastError } from '../../api/client';
import type { MySignupsResponse, MySignup } from '../../types/api';
export const SIGNUP_STATE_TEXT: Record<string, string> = {
  pending_review: '待审核',
  confirmed: '已确认',
  waitlisted: '候补',
  checked_in: '已签到',
  cancelled: '已取消',
  rejected: '未通过',
};

export interface MySignupCard {
  signupId: string;
  activityId: string;
  title: string;
  state: string;
  stateText: string;
  startsAt: string;
  venue: string;
  checkedInAt: string;
}

export function buildMySignupCards(res: MySignupsResponse): MySignupCard[] {
  const items: MySignup[] = res.items;
  return items.map((item: MySignup) => ({
    signupId: item.signup_id,
    activityId: item.activity_id,
    title: item.activity_title,
    state: item.signup_state,
    stateText: SIGNUP_STATE_TEXT[item.signup_state] ?? item.signup_state,
    startsAt: item.starts_at,
    venue: item.venue_name,
    checkedInAt: item.checked_in_at ?? '未签到',
  }));
}

export function listMeta(res: MySignupsResponse): { page: number; pageSize: number; total: number } {
  return { page: res.page, pageSize: res.page_size, total: res.total };
}

Page({
  data: { cards: [] as MySignupCard[], total: 0 },
  async onShow() {
    try {
      const res: MySignupsResponse = await apiGet<MySignupsResponse>('/api/mini/me/signups', {
        page: 1,
        page_size: 10,
      });
      const meta = listMeta(res);
      this.setData({ cards: buildMySignupCards(res), total: meta.total });
    } catch (err) {
      toastError(err);
    }
  },
});
