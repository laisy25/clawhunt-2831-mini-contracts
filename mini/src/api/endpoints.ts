/**
 * 页面 → 契约 → 消费方类型的绑定表。
 *
 * 每个页面列出「响应里被小程序代码实际消费的对象类型」及其在契约中的
 * 位置（pointer）：'' = data 根，'items[]' = 数组元素，'venue' = 子对象，
 * '@submit' = 表单提交返回（契约 x-submit）。tools/contract_audit.py 用它
 * 把「TS 非可选字段」与「契约 required」逐条对上，生成页面与字段对照表。
 */

export interface TypeBinding {
  /** mini/src/types/api.ts 里的接口名 */
  type: string;
  /** 契约 schema 内的位置 */
  pointer: string;
}

export interface PageBinding {
  page: string;
  route: string;
  /** 契约文件名（不含 .json） */
  contract: string;
  /** 该页调用的接口（与契约 x-endpoint 一致） */
  endpoint: string;
  bindings: TypeBinding[];
}

export const PAGE_BINDINGS: PageBinding[] = [
  {
    page: 'home',
    route: 'pages/home/index',
    contract: 'home',
    endpoint: '/api/mini/home',
    bindings: [
      { type: 'HomeResponse', pointer: '' },
      { type: 'HomeBanner', pointer: 'banners[]' },
      { type: 'QuickEntry', pointer: 'quick_entries[]' },
      { type: 'HomeStats', pointer: 'stats' },
      { type: 'Notice', pointer: 'notices[]' },
      { type: 'UpcomingActivity', pointer: 'upcoming_activities[]' },
    ],
  },
  {
    page: 'activity-list',
    route: 'pages/activity-list/index',
    contract: 'activity-list',
    endpoint: '/api/mini/activities',
    bindings: [
      { type: 'ActivityListResponse', pointer: '' },
      { type: 'ActivityDigest', pointer: 'items[]' },
      { type: 'StatusOption', pointer: 'status_options[]' },
    ],
  },
  {
    page: 'activity-detail',
    route: 'pages/activity-detail/index',
    contract: 'activity-detail',
    endpoint: '/api/mini/activities/{activity_id}',
    bindings: [
      { type: 'ActivityDetail', pointer: '' },
      { type: 'Venue', pointer: 'venue' },
      { type: 'Organizer', pointer: 'organizer' },
      { type: 'AgendaItem', pointer: 'agenda[]' },
      { type: 'Contact', pointer: 'contact' },
    ],
  },
  {
    page: 'activity-signup-result',
    route: 'pages/activity-signup-result/index',
    contract: 'activity-signup-result',
    endpoint: '/api/mini/activities/{activity_id}/signup-result',
    bindings: [
      { type: 'SignupResult', pointer: '' },
      { type: 'SignupAction', pointer: 'actions[]' },
    ],
  },
  {
    page: 'demand-square',
    route: 'pages/demand-square/index',
    contract: 'demand-square',
    endpoint: '/api/mini/demands',
    bindings: [
      { type: 'DemandSquareResponse', pointer: '' },
      { type: 'DemandDigest', pointer: 'items[]' },
      { type: 'DemandCategory', pointer: 'categories[]' },
    ],
  },
  {
    page: 'demand-detail',
    route: 'pages/demand-detail/index',
    contract: 'demand-detail',
    endpoint: '/api/mini/demands/{demand_id}',
    bindings: [
      { type: 'DemandDetail', pointer: '' },
      { type: 'BudgetRange', pointer: 'budget_range' },
      { type: 'DemandPublisher', pointer: 'publisher' },
      { type: 'DemandAttachment', pointer: 'attachments[]' },
    ],
  },
  {
    page: 'demand-publish',
    route: 'pages/demand-publish/index',
    contract: 'demand-publish',
    endpoint: '/api/mini/demands/form-options',
    bindings: [
      { type: 'DemandPublishOptions', pointer: '' },
      { type: 'PublishCategory', pointer: 'categories[]' },
      { type: 'BudgetRangeOption', pointer: 'budget_ranges[]' },
      { type: 'FormField', pointer: 'fields[]' },
      { type: 'DemandCreateResult', pointer: '@submit' },
    ],
  },
  {
    page: 'profile-verify',
    route: 'pages/profile-verify/index',
    contract: 'profile-verify',
    endpoint: '/api/mini/me/verification',
    bindings: [
      { type: 'VerificationInfo', pointer: '' },
      { type: 'VerificationField', pointer: 'required_fields[]' },
      { type: 'VerificationDocument', pointer: 'documents[]' },
    ],
  },
  {
    page: 'profile-me',
    route: 'pages/profile-me/index',
    contract: 'profile-me',
    endpoint: '/api/mini/me',
    bindings: [
      { type: 'ProfileMe', pointer: '' },
      { type: 'CompanyProfile', pointer: 'company' },
      { type: 'MemberStats', pointer: 'stats' },
      { type: 'MemberBadge', pointer: 'badges[]' },
    ],
  },
  {
    page: 'my-demands',
    route: 'pages/my-demands/index',
    contract: 'my-demands',
    endpoint: '/api/mini/me/demands',
    bindings: [
      { type: 'MyDemandsResponse', pointer: '' },
      { type: 'MyDemand', pointer: 'items[]' },
    ],
  },
  {
    page: 'my-signups',
    route: 'pages/my-signups/index',
    contract: 'my-signups',
    endpoint: '/api/mini/me/signups',
    bindings: [
      { type: 'MySignupsResponse', pointer: '' },
      { type: 'MySignup', pointer: 'items[]' },
    ],
  },
  {
    page: 'butler-chat',
    route: 'pages/butler-chat/index',
    contract: 'butler-chat',
    endpoint: '/api/mini/butler/messages',
    bindings: [
      { type: 'ButlerChat', pointer: '' },
      { type: 'ButlerMessage', pointer: 'messages[]' },
      { type: 'ButlerCard', pointer: 'messages[].card' },
    ],
  },
];
