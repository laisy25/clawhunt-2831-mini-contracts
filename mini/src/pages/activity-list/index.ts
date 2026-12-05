import { apiGet, toastError } from '../../api/client';
import type { ActivityListResponse, ActivityDigest, StatusOption } from '../../types/api';
export const ACTIVITY_STATUS_TEXT: Record<string, string> = {
  draft: '草稿',
  published: '报名中',
  full: '已满',
  finished: '已结束',
  cancelled: '已取消',
};

export const SIGNUP_STATE_TEXT: Record<string, string> = {
  pending_review: '待审核',
  confirmed: '已确认',
  waitlisted: '候补',
  checked_in: '已签到',
  cancelled: '已取消',
  rejected: '未通过',
};

export interface ActivityCard {
  id: string;
  title: string;
  cover: string;
  startsAt: string;
  endsAt: string;
  statusText: string;
  stateText: string;
  venue: string;
  seats: number;
  feeText: string;
}

export function buildActivityCards(res: ActivityListResponse): ActivityCard[] {
  const items: ActivityDigest[] = res.items;
  return items.map((item: ActivityDigest) => ({
    id: item.id,
    title: item.title,
    cover: item.cover_url ?? '',
    startsAt: item.starts_at,
    endsAt: item.ends_at,
    statusText: ACTIVITY_STATUS_TEXT[item.status] ?? item.status,
    stateText: SIGNUP_STATE_TEXT[item.signup_state] ?? item.signup_state,
    venue: item.venue_name,
    seats: item.remaining_seats,
    feeText: item.fee_fen === 0 ? '免费' : `¥${(item.fee_fen / 100).toFixed(0)}`,
  }));
}

export function buildStatusTabs(res: ActivityListResponse): Array<{ value: string; label: string }> {
  const options: StatusOption[] = res.status_options;
  return options.map((option: StatusOption) => ({ value: option.value, label: option.label }));
}

export function listMeta(res: ActivityListResponse): { total: number; page: number; pageSize: number; hasMore: boolean } {
  return { total: res.total, page: res.page, pageSize: res.page_size, hasMore: res.has_more };
}

Page({
  data: { cards: [] as ActivityCard[], tabs: [] as Array<{ value: string; label: string }>, meta: '' },
  async onLoad() {
    try {
      const res: ActivityListResponse = await apiGet<ActivityListResponse>('/api/mini/activities', {
        page: 1,
        page_size: 10,
        status: 'all',
      });
      const meta = listMeta(res);
      this.setData({
        cards: buildActivityCards(res),
        tabs: buildStatusTabs(res),
        meta: `${meta.page}/${meta.pageSize} 共 ${meta.total} 条${meta.hasMore ? '，还有更多' : ''}`,
      });
    } catch (err) {
      toastError(err);
    }
  },
});
