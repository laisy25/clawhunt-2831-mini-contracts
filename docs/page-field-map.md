# 页面与字段对照表（契约必需字段 ↔ 小程序使用点）

由 `python tools/render_field_map.py` 生成，勿手改。表格行来自
`contracts/mini/*.json` 与 `mini/src` 源码扫描，两侧不一致时 `pytest` 失败。

## 首页 · `home`

- 页面路由：`pages/home/index`
- 契约文件：`contracts/mini/home.json`
- 接口：`GET /api/mini/home`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `greeting` | 必需 | `HomeResponse.greeting` | `home/index.ts:19` |
| `banners` | 必需 | `HomeResponse.banners` | `home/index.ts:14` |
| `quick_entries` | 必需 | `HomeResponse.quick_entries` | `home/index.ts:15` |
| `stats` | 必需 | `HomeResponse.stats` | `home/index.ts:13` |
| `notices` | 必需 | `HomeResponse.notices` | `home/index.ts:16` |
| `upcoming_activities` | 可选 | `HomeResponse.upcoming_activities` | `home/index.ts:17` |
| `banners[].id` | 必需 | `HomeBanner.id` | `home/index.ts:21` |
| `banners[].title` | 必需 | `HomeBanner.title` | `home/index.ts:22` |
| `banners[].image_url` | 必需 | `HomeBanner.image_url` | `home/index.ts:23` |
| `banners[].target_type` | 必需 | `HomeBanner.target_type` | `home/index.ts:24` |
| `banners[].target_id` | 必需 | `HomeBanner.target_id` | `home/index.ts:24` |
| `quick_entries[].key` | 必需 | `QuickEntry.key` | `home/index.ts:27` |
| `quick_entries[].title` | 必需 | `QuickEntry.title` | `home/index.ts:28` |
| `quick_entries[].icon_url` | 必需 | `QuickEntry.icon_url` | `home/index.ts:29` |
| `quick_entries[].enabled` | 必需 | `QuickEntry.enabled` | `home/index.ts:30` |
| `stats.upcoming_activity_count` | 必需 | `HomeStats.upcoming_activity_count` | `home/index.ts:33` |
| `stats.unread_message_count` | 必需 | `HomeStats.unread_message_count` | `home/index.ts:34` |
| `stats.pending_demand_count` | 必需 | `HomeStats.pending_demand_count` | `home/index.ts:35` |
| `notices[].id` | 必需 | `Notice.id` | `home/index.ts:38` |
| `notices[].title` | 必需 | `Notice.title` | `home/index.ts:39` |
| `notices[].published_at` | 必需 | `Notice.published_at` | `home/index.ts:40` |
| `notices[].pinned` | 必需 | `Notice.pinned` | `home/index.ts:41` |
| `upcoming_activities[].id` | 必需 | `UpcomingActivity.id` | `home/index.ts:44` |
| `upcoming_activities[].title` | 必需 | `UpcomingActivity.title` | `home/index.ts:45` |
| `upcoming_activities[].starts_at` | 必需 | `UpcomingActivity.starts_at` | `home/index.ts:46` |
| `upcoming_activities[].venue_name` | 必需 | `UpcomingActivity.venue_name` | `home/index.ts:47` |
| `upcoming_activities[].remaining_seats` | 必需 | `UpcomingActivity.remaining_seats` | `home/index.ts:48` |

## 活动列表 · `activity-list`

- 页面路由：`pages/activity-list/index`
- 契约文件：`contracts/mini/activity-list.json`
- 接口：`GET /api/mini/activities`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `items` | 必需 | `ActivityListResponse.items` | `activity-list/index.ts:34` |
| `page` | 必需 | `ActivityListResponse.page` | `activity-list/index.ts:55` |
| `page_size` | 必需 | `ActivityListResponse.page_size` | `activity-list/index.ts:55` |
| `total` | 必需 | `ActivityListResponse.total` | `activity-list/index.ts:55` |
| `has_more` | 必需 | `ActivityListResponse.has_more` | `activity-list/index.ts:55` |
| `status_options` | 必需 | `ActivityListResponse.status_options` | `activity-list/index.ts:50` |
| `items[].id` | 必需 | `ActivityDigest.id` | `activity-list/index.ts:36` |
| `items[].title` | 必需 | `ActivityDigest.title` | `activity-list/index.ts:37` |
| `items[].cover_url` | 可选 | `ActivityDigest.cover_url` | `activity-list/index.ts:38` |
| `items[].starts_at` | 必需 | `ActivityDigest.starts_at` | `activity-list/index.ts:39` |
| `items[].ends_at` | 必需 | `ActivityDigest.ends_at` | `activity-list/index.ts:40` |
| `items[].status` | 必需 | `ActivityDigest.status` | `activity-list/index.ts:41`<br>`activity-list/index.ts:41` |
| `items[].signup_state` | 必需 | `ActivityDigest.signup_state` | `activity-list/index.ts:42`<br>`activity-list/index.ts:42` |
| `items[].venue_name` | 必需 | `ActivityDigest.venue_name` | `activity-list/index.ts:43` |
| `items[].remaining_seats` | 必需 | `ActivityDigest.remaining_seats` | `activity-list/index.ts:44` |
| `items[].fee_fen` | 必需 | `ActivityDigest.fee_fen` | `activity-list/index.ts:45`<br>`activity-list/index.ts:45` |
| `items[].tags` | 可选 | `ActivityDigest.tags` | — |
| `status_options[].value` | 必需 | `StatusOption.value` | `activity-list/index.ts:51` |
| `status_options[].label` | 必需 | `StatusOption.label` | `activity-list/index.ts:51` |

## 活动详情 · `activity-detail`

- 页面路由：`pages/activity-detail/index`
- 契约文件：`contracts/mini/activity-detail.json`
- 接口：`GET /api/mini/activities/{activity_id}`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `id` | 必需 | `ActivityDetail.id` | `activity-detail/index.ts:42` |
| `title` | 必需 | `ActivityDetail.title` | `activity-detail/index.ts:43` |
| `summary` | 可选 | `ActivityDetail.summary` | `activity-detail/index.ts:44` |
| `cover_url` | 可选 | `ActivityDetail.cover_url` | `activity-detail/index.ts:45` |
| `status` | 必需 | `ActivityDetail.status` | `activity-detail/index.ts:46` |
| `starts_at` | 必需 | `ActivityDetail.starts_at` | `activity-detail/index.ts:47` |
| `ends_at` | 必需 | `ActivityDetail.ends_at` | `activity-detail/index.ts:48` |
| `signup_deadline` | 必需 | `ActivityDetail.signup_deadline` | `activity-detail/index.ts:49` |
| `signup_state` | 必需 | `ActivityDetail.signup_state` | `activity-detail/index.ts:50`<br>`activity-detail/index.ts:51`<br>`activity-detail/index.ts:51` |
| `capacity` | 必需 | `ActivityDetail.capacity` | `activity-detail/index.ts:52` |
| `remaining_seats` | 必需 | `ActivityDetail.remaining_seats` | `activity-detail/index.ts:53` |
| `fee_fen` | 必需 | `ActivityDetail.fee_fen` | `activity-detail/index.ts:54` |
| `venue` | 必需 | `ActivityDetail.venue` | `activity-detail/index.ts:37` |
| `organizer` | 必需 | `ActivityDetail.organizer` | `activity-detail/index.ts:38` |
| `tags` | 必需 | `ActivityDetail.tags` | `activity-detail/index.ts:56` |
| `agenda` | 可选 | `ActivityDetail.agenda` | `activity-detail/index.ts:39` |
| `contact` | 可选 | `ActivityDetail.contact` | `activity-detail/index.ts:40` |
| `can_signup` | 必需 | `ActivityDetail.can_signup` | `activity-detail/index.ts:55` |
| `requirements` | 可选 | `ActivityDetail.requirements` | `activity-detail/index.ts:57` |
| `venue.name` | 必需 | `Venue.name` | `activity-detail/index.ts:58` |
| `venue.address` | 必需 | `Venue.address` | `activity-detail/index.ts:59` |
| `venue.lat` | 可选 | `Venue.lat` | — |
| `venue.lng` | 可选 | `Venue.lng` | — |
| `organizer.name` | 必需 | `Organizer.name` | `activity-detail/index.ts:60` |
| `organizer.avatar_url` | 可选 | `Organizer.avatar_url` | — |
| `agenda[].at` | 必需 | `AgendaItem.at` | `activity-detail/index.ts:61` |
| `agenda[].title` | 必需 | `AgendaItem.title` | `activity-detail/index.ts:61` |
| `contact.staff_name` | 必需 | `Contact.staff_name` | `activity-detail/index.ts:62` |
| `contact.qr_url` | 必需 | `Contact.qr_url` | `activity-detail/index.ts:62` |

## 报名结果 · `activity-signup-result`

- 页面路由：`pages/activity-signup-result/index`
- 契约文件：`contracts/mini/activity-signup-result.json`
- 接口：`GET /api/mini/activities/{activity_id}/signup-result`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `signup_id` | 必需 | `SignupResult.signup_id` | `activity-signup-result/index.ts:18` |
| `activity_id` | 必需 | `SignupResult.activity_id` | `activity-signup-result/index.ts:19` |
| `activity_title` | 必需 | `SignupResult.activity_title` | `activity-signup-result/index.ts:20` |
| `signup_state` | 必需 | `SignupResult.signup_state` | `activity-signup-result/index.ts:21` |
| `signup_state_label` | 必需 | `SignupResult.signup_state_label` | `activity-signup-result/index.ts:22` |
| `queue_position` | 必需 | `SignupResult.queue_position` | `activity-signup-result/index.ts:23` |
| `checked_in_at` | 必需 | `SignupResult.checked_in_at` | `activity-signup-result/index.ts:24` |
| `notice` | 必需 | `SignupResult.notice` | `activity-signup-result/index.ts:25` |
| `actions` | 必需 | `SignupResult.actions` | `activity-signup-result/index.ts:16` |
| `actions[].key` | 必需 | `SignupAction.key` | `activity-signup-result/index.ts:27` |
| `actions[].label` | 必需 | `SignupAction.label` | `activity-signup-result/index.ts:28` |
| `actions[].enabled` | 必需 | `SignupAction.enabled` | `activity-signup-result/index.ts:29` |

## 需求广场 · `demand-square`

- 页面路由：`pages/demand-square/index`
- 契约文件：`contracts/mini/demand-square.json`
- 接口：`GET /api/mini/demands`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `items` | 必需 | `DemandSquareResponse.items` | `demand-square/index.ts:29` |
| `page` | 必需 | `DemandSquareResponse.page` | `demand-square/index.ts:54` |
| `page_size` | 必需 | `DemandSquareResponse.page_size` | `demand-square/index.ts:54` |
| `total` | 必需 | `DemandSquareResponse.total` | `demand-square/index.ts:54` |
| `has_more` | 必需 | `DemandSquareResponse.has_more` | `demand-square/index.ts:54` |
| `categories` | 必需 | `DemandSquareResponse.categories` | `demand-square/index.ts:45` |
| `items[].id` | 必需 | `DemandDigest.id` | `demand-square/index.ts:31` |
| `items[].title` | 必需 | `DemandDigest.title` | `demand-square/index.ts:32` |
| `items[].summary` | 必需 | `DemandDigest.summary` | `demand-square/index.ts:33` |
| `items[].budget_fen` | 必需 | `DemandDigest.budget_fen` | `demand-square/index.ts:34` |
| `items[].status` | 必需 | `DemandDigest.status` | `demand-square/index.ts:35`<br>`demand-square/index.ts:35` |
| `items[].publisher_name` | 必需 | `DemandDigest.publisher_name` | `demand-square/index.ts:36` |
| `items[].city` | 可选 | `DemandDigest.city` | `demand-square/index.ts:37` |
| `items[].tags` | 可选 | `DemandDigest.tags` | `demand-square/index.ts:38` |
| `items[].published_at` | 可选 | `DemandDigest.published_at` | `demand-square/index.ts:39` |
| `items[].quote_count` | 必需 | `DemandDigest.quote_count` | `demand-square/index.ts:40` |
| `categories[].key` | 必需 | `DemandCategory.key` | `demand-square/index.ts:47` |
| `categories[].label` | 必需 | `DemandCategory.label` | `demand-square/index.ts:48` |
| `categories[].enabled` | 可选 | `DemandCategory.enabled` | `demand-square/index.ts:49` |

## 需求详情 · `demand-detail`

- 页面路由：`pages/demand-detail/index`
- 契约文件：`contracts/mini/demand-detail.json`
- 接口：`GET /api/mini/demands/{demand_id}`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `id` | 必需 | `DemandDetail.id` | `demand-detail/index.ts:44` |
| `title` | 必需 | `DemandDetail.title` | `demand-detail/index.ts:45` |
| `summary` | 必需 | `DemandDetail.summary` | `demand-detail/index.ts:46` |
| `budget_fen` | 必需 | `DemandDetail.budget_fen` | `demand-detail/index.ts:47`<br>`demand-detail/index.ts:49`<br>`demand-detail/index.ts:49` |
| `budget_range` | 必需 | `DemandDetail.budget_range` | `demand-detail/index.ts:40` |
| `status` | 必需 | `DemandDetail.status` | `demand-detail/index.ts:50`<br>`demand-detail/index.ts:50` |
| `visibility` | 必需 | `DemandDetail.visibility` | `demand-detail/index.ts:51` |
| `publisher` | 必需 | `DemandDetail.publisher` | `demand-detail/index.ts:41` |
| `tags` | 必需 | `DemandDetail.tags` | `demand-detail/index.ts:55` |
| `published_at` | 必需 | `DemandDetail.published_at` | `demand-detail/index.ts:56` |
| `deadline_at` | 必需 | `DemandDetail.deadline_at` | `demand-detail/index.ts:57` |
| `contact_visible` | 必需 | `DemandDetail.contact_visible` | `demand-detail/index.ts:58` |
| `quote_count` | 必需 | `DemandDetail.quote_count` | `demand-detail/index.ts:59` |
| `my_quote_state` | 必需 | `DemandDetail.my_quote_state` | `demand-detail/index.ts:60`<br>`demand-detail/index.ts:60` |
| `attachments` | 可选 | `DemandDetail.attachments` | `demand-detail/index.ts:42` |
| `budget_range.min_fen` | 必需 | `BudgetRange.min_fen` | `demand-detail/index.ts:48`<br>`demand-detail/index.ts:49` |
| `budget_range.max_fen` | 必需 | `BudgetRange.max_fen` | `demand-detail/index.ts:48`<br>`demand-detail/index.ts:49` |
| `publisher.name` | 必需 | `DemandPublisher.name` | `demand-detail/index.ts:52` |
| `publisher.company` | 必需 | `DemandPublisher.company` | `demand-detail/index.ts:53` |
| `publisher.verified` | 必需 | `DemandPublisher.verified` | `demand-detail/index.ts:54` |
| `attachments[].name` | 必需 | `DemandAttachment.name` | `demand-detail/index.ts:62` |
| `attachments[].url` | 必需 | `DemandAttachment.url` | `demand-detail/index.ts:63` |
| `attachments[].size_kb` | 可选 | `DemandAttachment.size_kb` | `demand-detail/index.ts:64` |

## 发布需求 · `demand-publish`

- 页面路由：`pages/demand-publish/index`
- 契约文件：`contracts/mini/demand-publish.json`
- 接口：`GET /api/mini/demands/form-options`
- 附带提交接口：`POST /api/mini/demands`（契约 `x-submit`）

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `categories` | 必需 | `DemandPublishOptions.categories` | `demand-publish/index.ts:12` |
| `budget_ranges` | 必需 | `DemandPublishOptions.budget_ranges` | `demand-publish/index.ts:13` |
| `deadline_max_days` | 必需 | `DemandPublishOptions.deadline_max_days` | `demand-publish/index.ts:27` |
| `fields` | 必需 | `DemandPublishOptions.fields` | `demand-publish/index.ts:14` |
| `draft_id` | 可选 | `DemandPublishOptions.draft_id` | `demand-publish/index.ts:34` |
| `categories[].key` | 必需 | `PublishCategory.key` | `demand-publish/index.ts:17` |
| `categories[].label` | 必需 | `PublishCategory.label` | `demand-publish/index.ts:18` |
| `categories[].enabled` | 必需 | `PublishCategory.enabled` | `demand-publish/index.ts:19` |
| `budget_ranges[].key` | 必需 | `BudgetRangeOption.key` | `demand-publish/index.ts:22` |
| `budget_ranges[].label` | 必需 | `BudgetRangeOption.label` | `demand-publish/index.ts:23` |
| `budget_ranges[].min_fen` | 必需 | `BudgetRangeOption.min_fen` | `demand-publish/index.ts:24`<br>`demand-publish/index.ts:25` |
| `budget_ranges[].max_fen` | 可选 | `BudgetRangeOption.max_fen` | `demand-publish/index.ts:25` |
| `fields[].key` | 必需 | `FormField.key` | `demand-publish/index.ts:29` |
| `fields[].label` | 必需 | `FormField.label` | `demand-publish/index.ts:30` |
| `fields[].required` | 必需 | `FormField.required` | `demand-publish/index.ts:31` |
| `fields[].max_length` | 必需 | `FormField.max_length` | `demand-publish/index.ts:32` |
| `@submit.id` | 必需 | `DemandCreateResult.id` | `demand-publish/index.ts:41` |
| `@submit.title` | 必需 | `DemandCreateResult.title` | `demand-publish/index.ts:41` |
| `@submit.status` | 必需 | `DemandCreateResult.status` | `demand-publish/index.ts:41` |
| `@submit.created_at` | 必需 | `DemandCreateResult.created_at` | `demand-publish/index.ts:41` |
| `@submit.next_action` | 必需 | `DemandCreateResult.next_action` | `demand-publish/index.ts:40` |

## 认证 · `profile-verify`

- 页面路由：`pages/profile-verify/index`
- 契约文件：`contracts/mini/profile-verify.json`
- 接口：`GET /api/mini/me/verification`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `status` | 必需 | `VerificationInfo.status` | `profile-verify/index.ts:19` |
| `status_label` | 必需 | `VerificationInfo.status_label` | `profile-verify/index.ts:20` |
| `required_fields` | 必需 | `VerificationInfo.required_fields` | `profile-verify/index.ts:16` |
| `documents` | 必需 | `VerificationInfo.documents` | `profile-verify/index.ts:17` |
| `submitted_at` | 必需 | `VerificationInfo.submitted_at` | `profile-verify/index.ts:28` |
| `reviewed_at` | 必需 | `VerificationInfo.reviewed_at` | `profile-verify/index.ts:29` |
| `reject_reason` | 必需 | `VerificationInfo.reject_reason` | `profile-verify/index.ts:30` |
| `can_resubmit` | 必需 | `VerificationInfo.can_resubmit` | `profile-verify/index.ts:31` |
| `required_fields[].key` | 必需 | `VerificationField.key` | `profile-verify/index.ts:22` |
| `required_fields[].label` | 必需 | `VerificationField.label` | `profile-verify/index.ts:22` |
| `required_fields[].filled` | 必需 | `VerificationField.filled` | `profile-verify/index.ts:21`<br>`profile-verify/index.ts:22` |
| `documents[].key` | 必需 | `VerificationDocument.key` | `profile-verify/index.ts:26` |
| `documents[].label` | 必需 | `VerificationDocument.label` | `profile-verify/index.ts:26` |
| `documents[].required` | 必需 | `VerificationDocument.required` | `profile-verify/index.ts:25` |
| `documents[].uploaded` | 必需 | `VerificationDocument.uploaded` | `profile-verify/index.ts:24` |

## 我的 · `profile-me`

- 页面路由：`pages/profile-me/index`
- 契约文件：`contracts/mini/profile-me.json`
- 接口：`GET /api/mini/me`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `member_id` | 必需 | `ProfileMe.member_id` | `profile-me/index.ts:22` |
| `nickname` | 必需 | `ProfileMe.nickname` | `profile-me/index.ts:23` |
| `avatar_url` | 可选 | `ProfileMe.avatar_url` | `profile-me/index.ts:24` |
| `company` | 必需 | `ProfileMe.company` | `profile-me/index.ts:18` |
| `level` | 可选 | `ProfileMe.level` | `profile-me/index.ts:27` |
| `level_label` | 必需 | `ProfileMe.level_label` | `profile-me/index.ts:28` |
| `verification_status` | 必需 | `ProfileMe.verification_status` | `profile-me/index.ts:29` |
| `stats` | 必需 | `ProfileMe.stats` | `profile-me/index.ts:19` |
| `badges` | 可选 | `ProfileMe.badges` | `profile-me/index.ts:20` |
| `joined_at` | 必需 | `ProfileMe.joined_at` | `profile-me/index.ts:32` |
| `company.name` | 必需 | `CompanyProfile.name` | `profile-me/index.ts:25` |
| `company.industry` | 必需 | `CompanyProfile.industry` | `profile-me/index.ts:25` |
| `company.city` | 必需 | `CompanyProfile.city` | `profile-me/index.ts:25` |
| `company.role` | 必需 | `CompanyProfile.role` | `profile-me/index.ts:26` |
| `stats.signup_count` | 必需 | `MemberStats.signup_count` | `profile-me/index.ts:30` |
| `stats.demand_count` | 必需 | `MemberStats.demand_count` | `profile-me/index.ts:30` |
| `stats.quote_count` | 必需 | `MemberStats.quote_count` | `profile-me/index.ts:30` |
| `badges[].key` | 必需 | `MemberBadge.key` | `profile-me/index.ts:31` |
| `badges[].label` | 必需 | `MemberBadge.label` | `profile-me/index.ts:31` |

## 我的需求 · `my-demands`

- 页面路由：`pages/my-demands/index`
- 契约文件：`contracts/mini/my-demands.json`
- 接口：`GET /api/mini/me/demands`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `items` | 必需 | `MyDemandsResponse.items` | `my-demands/index.ts:26` |
| `page` | 必需 | `MyDemandsResponse.page` | `my-demands/index.ts:39` |
| `page_size` | 必需 | `MyDemandsResponse.page_size` | `my-demands/index.ts:39` |
| `total` | 必需 | `MyDemandsResponse.total` | `my-demands/index.ts:39` |
| `items[].id` | 必需 | `MyDemand.id` | `my-demands/index.ts:28` |
| `items[].title` | 必需 | `MyDemand.title` | `my-demands/index.ts:29` |
| `items[].status` | 必需 | `MyDemand.status` | `my-demands/index.ts:30`<br>`my-demands/index.ts:30` |
| `items[].visibility` | 必需 | `MyDemand.visibility` | `my-demands/index.ts:31` |
| `items[].quote_count` | 必需 | `MyDemand.quote_count` | `my-demands/index.ts:32` |
| `items[].budget_fen` | 必需 | `MyDemand.budget_fen` | `my-demands/index.ts:33` |
| `items[].created_at` | 必需 | `MyDemand.created_at` | `my-demands/index.ts:34` |

## 我的报名 · `my-signups`

- 页面路由：`pages/my-signups/index`
- 契约文件：`contracts/mini/my-signups.json`
- 接口：`GET /api/mini/me/signups`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `items` | 必需 | `MySignupsResponse.items` | `my-signups/index.ts:24` |
| `page` | 必需 | `MySignupsResponse.page` | `my-signups/index.ts:38` |
| `page_size` | 必需 | `MySignupsResponse.page_size` | `my-signups/index.ts:38` |
| `total` | 必需 | `MySignupsResponse.total` | `my-signups/index.ts:38` |
| `items[].signup_id` | 必需 | `MySignup.signup_id` | `my-signups/index.ts:26` |
| `items[].activity_id` | 必需 | `MySignup.activity_id` | `my-signups/index.ts:27` |
| `items[].activity_title` | 必需 | `MySignup.activity_title` | `my-signups/index.ts:28` |
| `items[].signup_state` | 必需 | `MySignup.signup_state` | `my-signups/index.ts:29`<br>`my-signups/index.ts:30`<br>`my-signups/index.ts:30` |
| `items[].starts_at` | 必需 | `MySignup.starts_at` | `my-signups/index.ts:31` |
| `items[].venue_name` | 必需 | `MySignup.venue_name` | `my-signups/index.ts:32` |
| `items[].checked_in_at` | 必需 | `MySignup.checked_in_at` | `my-signups/index.ts:33` |

## 管家对话 · `butler-chat`

- 页面路由：`pages/butler-chat/index`
- 契约文件：`contracts/mini/butler-chat.json`
- 接口：`GET /api/mini/butler/messages`

| 契约路径 | 必需 | 消费方类型.字段 | 使用点（文件:行） |
| --- | --- | --- | --- |
| `conversation_id` | 必需 | `ButlerChat.conversation_id` | `butler-chat/index.ts:25` |
| `messages` | 必需 | `ButlerChat.messages` | `butler-chat/index.ts:23` |
| `quick_replies` | 必需 | `ButlerChat.quick_replies` | `butler-chat/index.ts:38` |
| `has_more` | 必需 | `ButlerChat.has_more` | `butler-chat/index.ts:39` |
| `messages[].id` | 必需 | `ButlerMessage.id` | `butler-chat/index.ts:29` |
| `messages[].role` | 必需 | `ButlerMessage.role` | `butler-chat/index.ts:30` |
| `messages[].kind` | 必需 | `ButlerMessage.kind` | `butler-chat/index.ts:31` |
| `messages[].text` | 必需 | `ButlerMessage.text` | `butler-chat/index.ts:32` |
| `messages[].created_at` | 必需 | `ButlerMessage.created_at` | `butler-chat/index.ts:33` |
| `messages[].card` | 可选 | `ButlerMessage.card` | `butler-chat/index.ts:27`<br>`butler-chat/index.ts:27` |
| `messages[]..card.title` | 必需 | `ButlerCard.title` | `butler-chat/index.ts:19` |
| `messages[]..card.action_url` | 必需 | `ButlerCard.action_url` | `butler-chat/index.ts:19` |

## 汇总

- 页面：12
- 契约字段行：218
- 其中必需字段：195
- 小程序源码使用点：232 处

每个必需字段至少 1 处使用点；`tests/test_consumer_sync.py` 与
`tests/test_page_contracts.py` 分别校验静态一致性与真实响应。
