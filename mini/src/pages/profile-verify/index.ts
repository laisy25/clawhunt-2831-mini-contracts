import { apiGet, toastError } from '../../api/client';
import type { VerificationInfo, VerificationField, VerificationDocument } from '../../types/api';
export interface VerificationVM {
  status: string;
  statusText: string;
  missingCount: number;
  fieldText: string[];
  docText: string[];
  submittedAt: string;
  reviewedAt: string;
  rejectReason: string;
  canResubmit: boolean;
}

export function buildVerificationVM(info: VerificationInfo): VerificationVM {
  const fields: VerificationField[] = info.required_fields;
  const documents: VerificationDocument[] = info.documents;
  return {
    status: info.status,
    statusText: info.status_label,
    missingCount: fields.filter((field: VerificationField) => !field.filled).length,
    fieldText: fields.map((field: VerificationField) => `${field.label}${field.filled ? ' 已填' : ' 待填'}（${field.key}）`),
    docText: documents.map((doc: VerificationDocument) => {
      const state = doc.uploaded ? '已上传' : '未上传';
      const required = doc.required ? '必需' : '选填';
      return `${doc.key} ${doc.label} ${state}（${required}）`;
    }),
    submittedAt: info.submitted_at ?? '',
    reviewedAt: info.reviewed_at ?? '',
    rejectReason: info.reject_reason ?? '',
    canResubmit: info.can_resubmit,
  };
}

Page({
  data: { vm: null as VerificationVM | null },
  async onShow() {
    try {
      const res: VerificationInfo = await apiGet<VerificationInfo>('/api/mini/me/verification');
      this.setData({ vm: buildVerificationVM(res) });
    } catch (err) {
      toastError(err);
    }
  },
});
