# 游戏全品类屏幕分类审计表（Screen Taxonomy）

仅在审计大型项目缺漏页面或跨品类参考时按需查阅，严禁不加筛选地全量塞入项目契约。

## 1. 启动与引导（Entry & Onboarding）
- `splash`（启动闪屏）、`login`（账号登录）、`announcement`（停服/更新公告）、`server-select`（选服）
- `character-create`（创角捏脸/选职业）、`opening-story`（序章演出）、`tutorial-overlay`（新手强/弱引导遮罩）

## 2. 核心循环（Core Loop）
- `home`（主城/大厅）、`quest`（主支线任务）、`preparation`（战前整备）、`stage-select`（章节/关卡选择）
- `battle-hud`（局内战斗 HUD）、`pause`（暂停菜单）、`fail-revive`（失败复活确认）、`settlement`（胜利/失败结算）

## 3. 角色与养成（Growth & Inventory）
- `inventory`（背包仓库）、`character`（角色详情/属性）、`equipment`（装备穿戴/强化）、`skills`（技能树/升级）
- `ascension`（突破/升星）、`companion`（宠物/伙伴）、`achievement`（成就奖杯）、`codex`（图鉴收集）

## 4. 商业化与经济（Economy & Monetization）
- `shop`（综合/直购商城）、`gacha`（抽卡/召唤）、`battle-pass`（战令通行证）、`subscription`（月卡/周卡）
- `currency-exchange`（资源兑换）、`ad-reward`（激励广告双倍/复活弹窗）

## 5. 运营回流（Live Ops）
- `sign-in`（七日/月度签到）、`daily-weekly`（日常/周常活跃度）、`event-hub`（限时活动中心）
- `limited-challenge`（限时高难活动）、`seasonal`（主题赛季）、`returner`（老玩家回归）

## 6. 社交与竞技（Social & Competition）
- `friends`（好友/助战）、`guild`（公会/联盟）、`chat`（聊天频道）、`mail`（系统邮件）、`player-profile`（个人名片）
- `pvp-lobby`（竞技场入口）、`matchmaking`（匹配等待）、`leaderboard`（排行榜）、`match-history`（战绩回放）

## 7. 策略与个性化（Strategy & Expression）
- `formation`（阵容站位编队）、`deck-builder`（卡组构筑）、`loadout`（战术配装）、`talent-planner`（天赋方案）
- `wardrobe`（时装外观）、`housing`（家园基建）、`photo-mode`（拍照分享）

## 8. 系统支持（Support & Settings）
- `settings`（画质/音效设置）、`controls`（键位/手柄自定义）、`accessibility`（色弱/字号无障碍）
- `account`（账号绑定/切换）、`customer-support`（客服反馈）、`redeem-code`（礼包码兑换）

## 准入筛查五问
1. 该页面承载核心循环中的哪一次关键状态跃迁？
2. 玩家进入该页最核心的 1 个主动作是什么？
3. 它属于首版必做（`must-have`）、品类深度（`genre-specific`）还是后续运营（`optional`）？
4. 能否合并为现有页面的子页签或轻量弹窗，而不埋没高频操作？
5. 它在空数据、未解锁、资源不足、活动过期或弱网断线时如何呈现？
