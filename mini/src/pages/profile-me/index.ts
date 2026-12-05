import { apiGet, toastError } from '../../api/client';
import type { ProfileMe, CompanyProfile, MemberStats, MemberBadge } from '../../types/api';
export interface ProfileVM {
  memberId: string;
  nickname: string;
  avatar: string;
  companyLine: string;
  role: string;
  level: string;
  levelLabel: string;
  verification: string;
  statsLine: string;
  badges: string[];
  joinedAt: string;
}

export function buildProfileVM(me: ProfileMe): ProfileVM {
  const company: CompanyProfile = me.company;
  const stats: MemberStats = me.stats;
  const badges: MemberBadge[] = me.badges ?? [];
  return {
    memberId: me.member_id,
    nickname: me.nickname,
    avatar: me.avatar_url ?? '',
    companyLine: `${company.name} · ${company.industry} · ${company.city}`,
    role: company.role,
    level: me.level ?? '',
    levelLabel: me.level_label,
    verification: me.verification_status,
    statsLine: `报名 ${stats.signup_count} · 需求 ${stats.demand_count} · 报价 ${stats.quote_count}`,
    badges: badges.map((badge: MemberBadge) => `${badge.key}:${badge.label}`),
    joinedAt: me.joined_at,
  };
}

Page({
  data: { vm: null as ProfileVM | null },
  async onShow() {
    try {
      const res: ProfileMe = await apiGet<ProfileMe>('/api/mini/me');
      this.setData({ vm: buildProfileVM(res) });
    } catch (err) {
      toastError(err);
    }
  },
});
