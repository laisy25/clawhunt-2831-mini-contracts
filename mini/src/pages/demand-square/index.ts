import { apiGet, toastError } from '../../api/client';
import type { DemandSquareResponse, DemandDigest, DemandCategory } from '../../types/api';
export const DEMAND_STATUS_TEXT: Record<string, string> = {
  pending_review: '待审核',
  published: '对接中',
  matched: '已匹配',
  closed: '已关闭',
  rejected: '未通过',
};

export function formatFen(fen: number): string {
  return fen === 0 ? '面议' : `¥${(fen / 100).toFixed(0)}`;
}

export interface DemandCard {
  id: string;
  title: string;
  summary: string;
  budget: string;
  statusText: string;
  publisher: string;
  city: string;
  tags: string[];
  publishedAt: string;
  quotes: number;
}

export function buildDemandCards(res: DemandSquareResponse): DemandCard[] {
  const items: DemandDigest[] = res.items;
  return items.map((item: DemandDigest) => ({
    id: item.id,
    title: item.title,
    summary: item.summary,
    budget: formatFen(item.budget_fen),
    statusText: DEMAND_STATUS_TEXT[item.status] ?? item.status,
    publisher: item.publisher_name,
    city: item.city ?? '不限',
    tags: item.tags ?? [],
    publishedAt: item.published_at ?? '',
    quotes: item.quote_count,
  }));
}

export function buildCategoryTabs(res: DemandSquareResponse): Array<{ key: string; label: string; disabled: boolean }> {
  const categories: DemandCategory[] = res.categories;
  return categories.map((category: DemandCategory) => ({
    key: category.key,
    label: category.label,
    disabled: category.enabled === false,
  }));
}

export function listMeta(res: DemandSquareResponse): { total: number; page: number; pageSize: number; hasMore: boolean } {
  return { total: res.total, page: res.page, pageSize: res.page_size, hasMore: res.has_more };
}

Page({
  data: { cards: [] as DemandCard[], tabs: [] as Array<{ key: string; label: string; disabled: boolean }> },
  async onLoad() {
    try {
      const res: DemandSquareResponse = await apiGet<DemandSquareResponse>('/api/mini/demands', {
        page: 1,
        page_size: 10,
      });
      this.setData({ cards: buildDemandCards(res), tabs: buildCategoryTabs(res) });
      const meta = listMeta(res);
      if (meta.hasMore) {
        wx.showToast({ title: `共 ${meta.total} 条需求`, icon: 'none' });
      }
    } catch (err) {
      toastError(err);
    }
  },
});
