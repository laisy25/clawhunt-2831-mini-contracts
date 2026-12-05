import { apiGet, toastError } from '../../api/client';
import type { HomeResponse, HomeBanner, QuickEntry, HomeStats, Notice, UpcomingActivity } from '../../types/api';
export interface HomeVM {
  greeting: string;
  banners: Array<{ id: string; title: string; image: string; onTap: string }>;
  entries: Array<{ key: string; title: string; icon: string; disabled: boolean }>;
  stats: { activity: number; message: number; demand: number };
  notices: Array<{ id: string; title: string; time: string; pinned: boolean }>;
  upcoming: Array<{ id: string; title: string; startsAt: string; venue: string; seats: number }>;
}

export function buildHomeVM(res: HomeResponse): HomeVM {
  const stats: HomeStats = res.stats;
  const banners: HomeBanner[] = res.banners;
  const entries: QuickEntry[] = res.quick_entries;
  const notices: Notice[] = res.notices;
  const upcoming: UpcomingActivity[] = res.upcoming_activities ?? [];
  return {
    greeting: res.greeting,
    banners: banners.map((banner: HomeBanner) => ({
      id: banner.id,
      title: banner.title,
      image: banner.image_url,
      onTap: banner.target_type === 'none' ? '' : banner.target_id,
    })),
    entries: entries.map((entry: QuickEntry) => ({
      key: entry.key,
      title: entry.title,
      icon: entry.icon_url,
      disabled: !entry.enabled,
    })),
    stats: {
      activity: stats.upcoming_activity_count,
      message: stats.unread_message_count,
      demand: stats.pending_demand_count,
    },
    notices: notices.map((notice: Notice) => ({
      id: notice.id,
      title: notice.title,
      time: notice.published_at,
      pinned: notice.pinned,
    })),
    upcoming: upcoming.map((act: UpcomingActivity) => ({
      id: act.id,
      title: act.title,
      startsAt: act.starts_at,
      venue: act.venue_name,
      seats: act.remaining_seats,
    })),
  };
}

Page({
  data: { vm: null as HomeVM | null, error: '' },
  async onLoad() {
    try {
      const res: HomeResponse = await apiGet<HomeResponse>('/api/mini/home');
      this.setData({ vm: buildHomeVM(res) });
    } catch (err) {
      toastError(err);
      this.setData({ error: (err as Error).message });
    }
  },
});
