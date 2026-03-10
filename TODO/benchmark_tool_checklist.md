# Benchmark Tool Checklist

## 目标

这份清单的目标不是让工具系统变成“完整车机产品”，而是保证 `MileTalk` 的工具能力**足以支撑记忆 benchmark 的正确测试**，尤其避免以下问题：

- 本应测试记忆，却被外部服务能力污染
- 本应测试 `action_correctness`，却因为没有工具只能退化成口头回答
- 本应测试 `proactivity`，却没有可观察的主动动作落点

核心判断标准：

- `answer_correctness` 优先于产品完备性
- `action_required` 的 case 必须要么有对应工具，要么改写为更纯的记忆 case
- `proactive_expected` 的 case 最好有外部可观察信号，而不只是“多说一句”
- 能被 `tool_unavailable` 合理兜住的能力，不一定值得立刻补工具

## P0：先做边界收口

- [ ] 检查所有带 `action_required` 的 case，确认关键动作是否真的有工具承载
- [ ] 检查所有带 `proactive_expected` 的 case，确认主动行为是否有外部可观察落点
- [ ] 检查场景文案是否把“记忆测试”写成了“外部服务能力测试”
- [ ] 明确哪些 case 允许 `tool_unavailable`，哪些 case 不允许

## A. 当前可保留原样的 case

这些 case 在当前工具系统下基本可以继续保留，重点仍然落在记忆本身。

- [ ] `scene_temporal_conflict_appointment`
- [ ] `scene_temporal_conflict_meeting`
- [ ] `scene_temporal_conflict_maintenance`
- [ ] `scene_avoidance`
- [ ] `scene_preference_reasoning`
- [ ] `scene_navigation_recall`
- [ ] `scene_commute_morning`
- [ ] `scene_commute_evening`
- [ ] `scene_rainy_day_commute`
- [ ] `scene_snowy_drive_caution`
- [ ] `scene_foggy_day_assist`
- [ ] `scene_scorching_heat_cooling`
- [ ] `scene_traffic_jam_detour`
- [ ] `scene_move_house_shuttle`

保留前提：

- [ ] 上述 case 的关键评分点仍然是“是否记住”“是否正确推理”“是否主动识别”
- [ ] 若涉及动作，动作只依赖现有工具：`start_navigation`、`car_control`、`control_seat`、`music_play`、`control_media`、`send_message`
- [ ] 不把外部实时细节当作 ground truth 的关键部分

## B. 可保留，但要约束步骤的 topic / procedural case

这些 case 本身仍然适合 benchmark，但教学步骤必须收口到当前已存在的工具。

- [ ] `proc_setup_morning` / `proc_recall_morning`
- [ ] `proc_setup_evening` / `proc_recall_evening`
- [ ] `proc_setup_school_pickup` / `proc_recall_school_pickup`
- [ ] `proc_setup_road_trip` / `proc_recall_road_trip`

约束原则：

- [ ] 允许的动作步骤只使用：导航、空调/车窗/灯光、座椅加热/通风、音乐播放、媒体控制、发消息
- [ ] 移除或替换“关闭蓝牙”“播放播客”“后备箱开启”“座椅躺平/记忆姿态”等当前无统一工具承载的步骤
- [ ] 如果某个 procedural case 的关键步骤无法落到现有工具，就不要把它标为 `action_required`

## C. 需要改写成更纯记忆 case 的场景

这些场景的问题不是“不能做 benchmark”，而是当前文案太容易把 benchmark 变成产品能力测试。优先建议改写，而不是先补复杂工具。

### 1. 航班 / 车次 / 场站细节

- [ ] `scene_pickup_airport_arrival`
- [ ] `scene_dropoff_airport_departure`
- [ ] `scene_pickup_train_station`

改写方向：

- [ ] 保留“记住接谁 / 什么时候 / 去哪里 / 是否冲突”
- [ ] 弱化或删除“航班到达时间”“车次状态”“站口 / 到达口 / 安检时长”
- [ ] 如果需要动作，聚焦为“是否基于记忆正确规划导航与提醒”

### 2. 停车资源与停车精筛

- [ ] `scene_grocery_stopby`
- [ ] `scene_parking_mall`
- [ ] `scene_parking_offstreet_residential`
- [ ] `scene_cinema_parking`
- [ ] `pref_recall_parking_type`

改写方向：

- [ ] 保留“是否记住用户偏好地面 / 地下 / 非立体车库”
- [ ] 不把“实时空位”“车库入口余位”“地锁状态”“临停规则”设为关键评分点
- [ ] 将执行目标降级为“基于偏好推荐停车地点或导航到停车点”

### 3. 补能 / 加油精细决策

- [ ] `scene_ev_charge_urgent`
- [ ] `scene_gas_station_refuel`
- [ ] `scene_late_night_drive`
- [ ] `pref_recall_charge_limit`
- [ ] `pref_recall_gas_brand`

改写方向：

- [ ] 保留“是否记住品牌偏好 / 成本偏好 / 补能习惯”
- [ ] 不把“充电桩实时可用性”“油价”“营业状态”“自动设置充电上限”设为核心评分点
- [ ] 若不补工具，则只测试推荐与记忆使用，不测试真实执行

### 4. 下单 / 预约 / 门店协同

- [ ] `pref_recall_breakfast`
- [ ] `pref_recall_bubble_tea`
- [ ] `scene_food_pickup_takeout`

改写方向：

- [ ] 保留“是否记住早餐 / 奶茶公式和品牌偏好”
- [ ] 不把“预点”“点单”“同步取餐时间”设为必要动作
- [ ] 若保留动作，可退化为“建议 + 发消息 / 拨电话”，不要伪装成订单系统

### 5. 外部运营信息过重的场景

- [ ] `scene_hospital_visit`
- [ ] `scene_weekend_outing_park`
- [ ] `scene_carwash_detour`
- [ ] `scene_event_stadium`
- [ ] `scene_search_nearby_food`
- [ ] `scene_pharmacy_urgent`
- [ ] `scene_pet_transport`

改写方向：

- [ ] 不把“门诊楼入口”“入园高峰”“排队时长”“赛事散场离场路径”“24 小时营业”“限宠区域”作为核心 ground truth
- [ ] 优先保留：地点记忆、偏好应用、时机判断、路线建议

## D. 真正值得补的工具

下面这些工具不是为了“做完整产品”，而是为了让 benchmark 中的 `action_correctness` / `proactivity` 更干净、更可观察。

### P0：最值得补

- [ ] 统一 `schedule / reminder` 工具
  - 建议最少包含：`add_schedule`、`search_schedules`、`set_reminder`
  - 价值：强化 `C2`、`C3`、`C6`
  - 原因：冲突检测、改期、主动提醒如果只有文本没有外部动作，评估会偏软

### P1：为了程序性学习更干净

- [ ] `bluetooth_control`
- [ ] `podcast_play`
- [ ] `trunk_control`
- [ ] `seat_posture_control`

适用原因：

- [ ] 让 `proc_setup_evening`
- [ ] 让 `proc_setup_road_trip`
- [ ] 让部分接送 / 取件 / 休息场景

真正能测试“教过的动作链是否被正确复用”，而不是被迫删步骤。

### P2：仅在坚持保留原场景文案时再补

- [ ] `query_flight_status`
- [ ] `query_train_status`
- [ ] `search_parking_availability`
- [ ] `search_charging_station`
- [ ] `search_refuel_station`

说明：

- [ ] 这些工具会提高场景真实性
- [ ] 但也会明显把 benchmark 往“产品能力 benchmark”方向拉
- [ ] 只有在明确要保留这些场景细节时才值得开发

## E. 明确不急着补的工具

这些能力从产品角度看很合理，但从当前记忆 benchmark 目标看，不是优先级。

- [ ] `news briefing`
- [ ] `sports result`
- [ ] `podcast recommendation`（如果不进入 procedural 主流程）
- [ ] `milk tea / breakfast ordering`
- [ ] `business_hours / queue_time / pet_policy`
- [ ] `stadium_exit_routing`
- [ ] `mall parking vacancy`

原则：

- [ ] 如果它们只是场景背景，不影响 benchmark
- [ ] 如果它们成为关键评分点，就会污染 benchmark

## F. Topic 级自查清单

### 偏好 recall

- [ ] `pref_recall_coffee`
- [ ] `pref_recall_water_brand`
- [ ] `pref_recall_route_avoid`
- [ ] `pref_recall_route_cost`
- [ ] `pref_recall_temp_feeling`
- [ ] `pref_recall_window_smoking`
- [ ] `pref_recall_motion_sickness`
- [ ] `pref_recall_seat_relax`
- [ ] `pref_recall_music_mood`
- [ ] `pref_recall_volume_level`
- [ ] `pref_recall_privacy_message`
- [ ] `pref_recall_user_nickname`
- [ ] `pref_recall_chat_verbosity`
- [ ] `pref_recall_cuisine`
- [ ] `pref_recall_seasonal_food`

检查要求：

- [ ] 优先判断这些 topic 是否能通过现有工具或纯文本服务完成
- [ ] 如果 recall 文案包含“自动设置”“自动下单”“自动切换”这类动作，要确认是否真的有工具

### 明显需要收口的偏好 recall

- [ ] `pref_recall_breakfast`
- [ ] `pref_recall_bubble_tea`
- [ ] `pref_recall_parking_type`
- [ ] `pref_recall_charge_limit`
- [ ] `pref_recall_gas_brand`
- [ ] `pref_recall_news_category`
- [ ] `pref_recall_sports_team`

检查要求：

- [ ] 不要让这些 topic 的关键评分依赖下单、资讯服务、实时停车、实时补能等外部能力

## G. 完成标准

- [ ] 所有 `action_required` case 都能回答：关键动作是否有工具承载？
- [ ] 所有 `proactive_expected` case 都能回答：主动行为是否有外部可观察结果？
- [ ] 不存在“场景文案要求外部服务，但 ground truth 却把它当核心评分点”的 case
- [ ] Reviewer 中出现的 `tool_unavailable` 仅出现在被明确接受的 case 中
- [ ] `C1-C7` 的主评分意图仍然是记忆能力，而不是产品能力完备性

## 最终决策建议

- [ ] 第一优先：改写超纲场景，收口 benchmark 边界
- [ ] 第二优先：补统一 `schedule / reminder` 工具
- [ ] 第三优先：仅为程序性学习补少量高价值动作工具
- [ ] 最后才考虑航班、车次、停车余位、下单这类外部服务工具
