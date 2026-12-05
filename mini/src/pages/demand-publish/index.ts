import { apiGet, apiPost, toastError } from '../../api/client';
import type { DemandPublishOptions, PublishCategory, BudgetRangeOption, FormField, DemandCreateResult } from '../../types/api';
export interface PublishFormVM {
  categories: Array<{ key: string; label: string; disabled: boolean }>;
  ranges: Array<{ key: string; label: string; minFen: number; maxFen: number }>;
  maxDays: number;
  fields: Array<{ key: string; label: string; required: boolean; maxLength: number }>;
  draftId: string;
}

export function buildPublishForm(options: DemandPublishOptions): PublishFormVM {
  const categories: PublishCategory[] = options.categories;
  const ranges: BudgetRangeOption[] = options.budget_ranges;
  const fields: FormField[] = options.fields;
  return {
    categories: categories.map((category: PublishCategory) => ({
      key: category.key,
      label: category.label,
      disabled: !category.enabled,
    })),
    ranges: ranges.map((range: BudgetRangeOption) => ({
      key: range.key,
      label: range.label,
      minFen: range.min_fen,
      maxFen: range.max_fen ?? range.min_fen,
    })),
    maxDays: options.deadline_max_days,
    fields: fields.map((field: FormField) => ({
      key: field.key,
      label: field.label,
      required: field.required,
      maxLength: field.max_length,
    })),
    draftId: options.draft_id ?? '',
  };
}

export async function submitDemand(payload: Record<string, unknown>): Promise<string> {
  const created: DemandCreateResult = await apiPost<DemandCreateResult>('/api/mini/demands', payload);
  wx.showToast({ title: created.next_action, icon: 'none' });
  return `${created.id}|${created.title}|${created.status}|${created.created_at}`;
}

Page({
  data: { form: null as PublishFormVM | null, submitting: false },
  async onLoad() {
    try {
      const res: DemandPublishOptions = await apiGet<DemandPublishOptions>('/api/mini/demands/form-options');
      this.setData({ form: buildPublishForm(res) });
    } catch (err) {
      toastError(err);
    }
  },
  async onSubmit(event: { detail: { value: Record<string, unknown> } }) {
    this.setData({ submitting: true });
    try {
      const result = await submitDemand(event.detail.value);
      wx.redirectTo({ url: `/pages/my-demands/index?created=${result}` });
    } catch (err) {
      toastError(err);
    } finally {
      this.setData({ submitting: false });
    }
  },
});
