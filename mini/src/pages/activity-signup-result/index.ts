import { apiGet, toastError } from '../../api/client';
import type { SignupResult, SignupAction } from '../../types/api';
export interface SignupResultVM {
  signupId: string;
  activityId: string;
  activityTitle: string;
  state: string;
  stateText: string;
  queue: number;
  checkedInAt: string;
  notice: string;
  actions: Array<{ key: string; label: string; disabled: boolean }>;
}

export function buildSignupResultVM(result: SignupResult): SignupResultVM {
  const actions: SignupAction[] = result.actions;
  return {
    signupId: result.signup_id,
    activityId: result.activity_id,
    activityTitle: result.activity_title,
    state: result.signup_state,
    stateText: result.signup_state_label,
    queue: result.queue_position,
    checkedInAt: result.checked_in_at ?? '未签到',
    notice: result.notice,
    actions: actions.map((action: SignupAction) => ({
      key: action.key,
      label: action.label,
      disabled: !action.enabled,
    })),
  };
}

Page({
  data: { vm: null as SignupResultVM | null, error: '' },
  async onLoad(query: Record<string, string>) {
    try {
      const res: SignupResult = await apiGet<SignupResult>(
        `/api/mini/activities/${query.activityId}/signup-result`,
        { signup_id: query.signupId },
      );
      this.setData({ vm: buildSignupResultVM(res) });
    } catch (err) {
      toastError(err);
      this.setData({ error: (err as Error).message });
    }
  },
});
