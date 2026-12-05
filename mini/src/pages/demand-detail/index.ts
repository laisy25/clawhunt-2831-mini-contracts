import { apiGet, toastError } from '../../api/client';
import type { DemandDetail, BudgetRange, DemandPublisher, DemandAttachment } from '../../types/api';
export const DEMAND_STATUS_TEXT: Record<string, string> = {
  pending_review: '待审核',
  published: '对接中',
  matched: '已匹配',
  closed: '已关闭',
  rejected: '未通过',
};

export const QUOTE_STATE_TEXT: Record<string, string> = {
  none: '未报价',
  submitted: '已报价',
  accepted: '已中标',
  rejected: '未中标',
};

export interface DemandDetailVM {
  id: string;
  title: string;
  summary: string;
  budgetText: string;
  rangeText: string;
  withinRange: boolean;
  statusText: string;
  visibilityText: string;
  publisherName: string;
  publisherCompany: string;
  publisherVerified: boolean;
  tags: string[];
  publishedAt: string;
  deadlineAt: string;
  contactVisible: boolean;
  quoteCount: number;
  quoteState: string;
  attachments: Array<{ name: string; url: string; sizeKb: number }>;
}

export function buildDemandDetailVM(detail: DemandDetail): DemandDetailVM {
  const range: BudgetRange = detail.budget_range;
  const publisher: DemandPublisher = detail.publisher;
  const attachments: DemandAttachment[] = detail.attachments ?? [];
  return {
    id: detail.id,
    title: detail.title,
    summary: detail.summary,
    budgetText: `¥${(detail.budget_fen / 100).toFixed(0)}`,
    rangeText: `¥${(range.min_fen / 100).toFixed(0)} – ¥${(range.max_fen / 100).toFixed(0)}`,
    withinRange: detail.budget_fen >= range.min_fen && detail.budget_fen <= range.max_fen,
    statusText: DEMAND_STATUS_TEXT[detail.status] ?? detail.status,
    visibilityText: detail.visibility === 'public' ? '公开' : '仅会员可见',
    publisherName: publisher.name,
    publisherCompany: publisher.company,
    publisherVerified: publisher.verified,
    tags: detail.tags,
    publishedAt: detail.published_at,
    deadlineAt: detail.deadline_at,
    contactVisible: detail.contact_visible,
    quoteCount: detail.quote_count,
    quoteState: QUOTE_STATE_TEXT[detail.my_quote_state] ?? detail.my_quote_state,
    attachments: attachments.map((file: DemandAttachment) => ({
      name: file.name,
      url: file.url,
      sizeKb: file.size_kb ?? 0,
    })),
  };
}

Page({
  data: { vm: null as DemandDetailVM | null, error: '' },
  async onLoad(query: Record<string, string>) {
    try {
      const res: DemandDetail = await apiGet<DemandDetail>(`/api/mini/demands/${query.id}`);
      this.setData({ vm: buildDemandDetailVM(res) });
    } catch (err) {
      toastError(err);
      this.setData({ error: (err as Error).message });
    }
  },
});
