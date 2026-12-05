import { apiGet, toastError } from '../../api/client';
import type { MyDemandsResponse, MyDemand } from '../../types/api';
export const DEMAND_STATUS_TEXT: Record<string, string> = {
  pending_review: '待审核',
  published: '对接中',
  matched: '已匹配',
  closed: '已关闭',
  rejected: '未通过',
};

function formatFen(fen: number): string {
  return fen === 0 ? '面议' : `¥${(fen / 100).toFixed(0)}`;
}

export interface MyDemandCard {
  id: string;
  title: string;
  statusText: string;
  visibilityText: string;
  quotes: number;
  budget: string;
  createdAt: string;
}

export function buildMyDemandCards(res: MyDemandsResponse): MyDemandCard[] {
  const items: MyDemand[] = res.items;
  return items.map((item: MyDemand) => ({
    id: item.id,
    title: item.title,
    statusText: DEMAND_STATUS_TEXT[item.status] ?? item.status,
    visibilityText: item.visibility === 'members_only' ? '仅会员可见' : '公开',
    quotes: item.quote_count,
    budget: formatFen(item.budget_fen),
    createdAt: item.created_at,
  }));
}

export function listMeta(res: MyDemandsResponse): { page: number; pageSize: number; total: number } {
  return { page: res.page, pageSize: res.page_size, total: res.total };
}

Page({
  data: { cards: [] as MyDemandCard[], total: 0 },
  async onShow() {
    try {
      const res: MyDemandsResponse = await apiGet<MyDemandsResponse>('/api/mini/me/demands', {
        page: 1,
        page_size: 10,
      });
      const meta = listMeta(res);
      this.setData({ cards: buildMyDemandCards(res), total: meta.total });
    } catch (err) {
      toastError(err);
    }
  },
});
