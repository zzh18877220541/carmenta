# 测试索引

> **本文件是测试套件的唯一权威清单。**
>
> - 新增或修改测试前，**必须先读本文件**，确认是否已有等效测试，避免重复造测试。
> - 发现与当前需求冲突或已过时的测试，**先在此处删除条目并删掉测试**，再写新测试。
> - 每次增删测试，**同步更新本文件**。文件与实际测试不一致视为缺陷。

## 约定

- 所有正式测试必须是 pytest 能收集的 `def test_*` 函数（带 `assert`）。
  禁止 `__main__` 脚本风格的"伪测试"（pytest 收不到 = 无保护）。手动演示脚本放 `scripts/` 或 `examples/`，不放 `tests/`。
- 依赖随机的测试必须固定种子（如 `random.seed(...)`），保证确定性，禁止 flaky。
- 打真实 LLM / 网络的测试不进默认套件；如确需保留，用 `@pytest.mark.slow` 隔离并默认跳过。

---

## tests/cli/ — CLI 入口契约

### test_run_all_cli.py
- `test_top_level_help`: `run_all.py --help` 含所有子命令和参数名。
- `test_benchmark_profile_default`: `--help` 含默认 profile 标识（p001、smoke）和短测 profile（short-test）。
- `test_no_args_fails`: 不传参数时退出码非零。
- `test_unknown_step_fails`: 传非法 `--steps` 值时失败。
- `test_apply_short_test_profile_updates_compatibility_aliases`: `apply_profile("short-test")` 同步 `SESSION_COUNT` / `GAP_RANGE` 兼容别名和 compact packing。
- `test_benchmark_build_uses_profile_schedule_layout_by_default`: `benchmark_build.py` 未显式传 `--schedule-layout` 时尊重 profile 内的 layout。
- `test_run_all_does_not_override_profile_schedule_layout_by_default`: `run_all.py` 未显式传 `--schedule-layout` 时不覆盖 profile layout。
- `test_build_workload_help`: `build_workload.py --help` 正常且含 `--profile` / `short-test`。
- `test_eval_workload_help`: `eval_workload.py --help` 含 `--workload`、`--assistant-type`、`--max-sessions`、`--session-ids`。
- `test_benchmark_replay_help`: `benchmark_replay.py --help` 含预期参数、`--max-sessions`、`--session-ids` 与子命令。
- `test_batch_eval_help`: `batch_eval.py --help` 含 `--workload`、`--assistants`。
- `test_benchmark_rescore_help`: `benchmark_rescore.py --help` 含 `--run`、`--workload`、`--output-dir`。
- `test_benchmark_generate_profiles_help`: 含 `--count`、`--append`。
- `test_benchmark_build_help_includes_schedule_layout`: 含 `--schedule-layout`、`short-test` 及选项值。
- `test_no_benchmark_flag`: `eval_workload.py` 已移除旧 `--benchmark` 标志。
- `test_benchmark_replay_is_thin_wrapper_over_shared_eval`: replay 是共享 eval 的薄包装，正确传 run_mode 与 benchmark 元数据开关。
- `test_shared_replay_passes_benchmark_metadata_to_pipeline`: 从 workload JSON 读 profile_id/answer_bank_version 并透传 pipeline。
- `test_shared_replay_passes_max_sessions_to_pipeline`: replay CLI 的 `--max-sessions` 覆盖本次执行 session 上限。
- `test_shared_replay_passes_session_ids_to_pipeline`: replay CLI 的 `--session-ids` 只执行指定 session，方便局部生成调试。
- `test_benchmark_rescore_recomputes_case_scores_from_existing_run`: `benchmark_rescore.py` 可用既有 run 的 `reviews.json` 和 workload 离线重算 case scores。
- `test_append_uses_next_available_profile_id`: `--append` 时 profile ID 自增。
- `test_diversity_hint_is_passed_to_generate_profile`: 批量生成 profile 携带含性别/城市约束的 diversity_hint，城市各异。
- `test_build_path_creates_prompt_callback_factory_by_default`: build 默认创建启用的 PromptLoggingCallbackFactory。

---

## tests/core/ — 核心数据模型与工具

### test_assistant_registry.py
- `test_get_assistant_config_supports_generic_api`: GENERIC_API 配置返回合法 name/endpoint/timeout。
- `test_get_assistant_config_defaults_carmenta_to_benchmark_mode`: CARMENTA（字符串）默认 enable_skills=False。
- `test_get_assistant_config_defaults_carmenta_enum_to_benchmark_mode`: CARMENTA（枚举）默认 enable_skills=False。
- `test_get_assistant_config_supports_all_registered_assistant_types`: 所有已注册类型都能取到合法配置。
- `test_create_assistant_supports_independent_oracle`: create_assistant(ORACLE) 创建独立 OracleAssistant，不继承 Carmenta。
- `test_create_assistant_uses_carmenta_benchmark_defaults`: create_assistant(CARMENTA) 用默认 enable_skills=False 实例化。
- `test_create_assistant_allows_carmenta_skill_override`: enable_skills=True 可覆盖默认。
- `test_generic_adapter_initialization_uses_full_capabilities_mapping`: GenericAPIAdapter 按 name_mapping 正确转换工具调用响应字段。
- `test_generic_adapter_unwraps_protocol_arguments_field`: GenericAPIAdapter 对协议默认 `arguments` 参数字段直接解包，避免工具参数多包一层。
- `test_generic_adapter_reset_reports_protocol_errors`: GenericAPIAdapter reset 失败时展示协议返回的 message/errors，避免错误原因被打印成空。
- `test_generic_adapter_sends_full_current_session_history`: 外部协议 payload 携带当前 session 全量历史，不再只传最近 4 轮。

### test_output_patches.py
- `test_fix_json_output_unwraps_markdown_and_message_content`: 剥 Markdown 代码块并提取 JSON。
- `test_fix_json_output_extracts_json_from_mixed_text`: 从夹杂文字中提取 JSON 对象。
- `test_fix_json_output_repairs_missing_comma_between_fields`: 修复字段间缺逗号。
- `test_legacy_compatibility_apis_are_not_exported`: 旧版兼容 API 已从 output_patches 移除。

### test_protocol_scaffold.py
- `test_register_common_protocol_routes_mounts_protocol_endpoints`: 挂载 /health、/reset、/session/start、/session/end、/capabilities 并返回预期响应。
- `test_sync_runtime_context_overwrites_stale_external_location`: 外部协议服务器同步新 `current_location` 时覆盖旧导航状态，避免跨 session 位置污染。
- `test_mem0_messages_include_session_history_without_location_or_city`: Mem0 LLM messages 注入当前 session 历史，但不注入城市或当前位置。

### test_sandbox_map.py
- `test_factory_returns_sandbox_client`: get_map_provider() 返回 SandboxMapClient 且可用。
- `test_search_poi_exact_name`: 精确名称搜 POI，首条名称/坐标匹配。
- `test_search_poi_category_alias`: "gym" 关键词结果 typecode 均为 gym。
- `test_search_poi_no_city_searches_all_worlds`: 不指定城市跨世界搜索有效。
- `test_search_poi_empty_keywords_no_types_returns_empty`: 空关键词返回空。
- `test_geocode_full_address`: 完整地址 geocode 返回精确坐标。
- `test_geocode_unknown_returns_none`: 不存在地址 geocode 返回 None。
- `test_search_poi_by_type_residential_limit_50`: 按住宅类型搜索受页面上限约束且 type_name 一致。
- `test_search_poi_by_type_school_keyword`: 学校级别关键词结果名称均含关键词。
- `test_search_poi_by_amap_typecode`: 传高德 typecode 正确匹配类别。
- `test_search_poi_around_distance_sorted`: 周边结果按距离升序且在半径内。
- `test_search_poi_around_with_keyword`: 周边+关键词过滤结果 typecode 匹配。
- `test_plan_driving_route_basic`: 基础路线返回合理 polyline/距离/时长/途经道路。
- `test_plan_driving_route_from_mid_route_coordinate`: 以路线中点为起点重规划可行。
- `test_plan_driving_route_with_waypoints`: 带途经点路线有效且距离不短于直达。
- `test_route_polyline_feeds_stage_locations`: polyline 被导航模拟器消费生成正确阶段位置。
- `test_route_location_fallbacks_keep_coordinates`: polyline 采样不足时中间 stage 仍有兜底坐标，并保留起点地址。
- `test_plan_driving_route_cross_city`: 跨城路线里程/时长合理且含城际高速名。
- `test_route_invalid_coords_returns_none`: 非法坐标返回 None。
- `test_queries_deterministic`: 相同查询两次结果完全一致。

### test_shared_tools_validation.py
工具参数校验：非法参数返回 INVALID_ARGUMENT 并指明字段。
- `test_car_control_rejects_out_of_range_temperature`: 空调设温越界 → 报 param.temperature。
- `test_control_seat_rejects_invalid_level`: 座椅加热级别越界 → 报 level。
- `test_control_seat_supports_position_preset`: 座椅 flat 预设成功。
- `test_music_play_requires_at_least_one_selector`: music_play 无选择器报错。
- `test_control_media_requires_volume_for_volume_set`: volume_set 缺 volume 报错。
- `test_control_media_supports_bluetooth_off`: bluetooth_off 成功。
- `test_control_media_requires_content_for_podcast_play`: 播客缺 content 报错。
- `test_control_media_supports_podcast_playback`: 播客带内容成功。
- `test_start_navigation_rejects_unknown_route_preference`: 未知路线偏好报错。
- `test_car_control_supports_tailgate_open`: 开尾门成功。
- `test_search_poi_rejects_blank_keywords`: 空白关键词报错。
- `test_search_poi_around_rejects_invalid_location`: 周边搜索非法 location 报错。
- `test_query_traffic_rejects_invalid_radius`: 交通查询半径越界报错。
- `test_query_traffic_uses_current_sandbox_route_roads`: 当前导航路线存在时，路况查询直接使用沙盒 route roads。
- `test_query_traffic_road_name_is_deterministic_without_world_agent`: 显式 road_name 路况查询规则化且确定性，不再依赖 WorldKnowledge。
- `test_query_traffic_without_route_uses_synthetic_sandbox_roads`: 无当前路线时生成虚构 sandbox road，不回落到真实道路名。
- `test_get_weather_rejects_invalid_days_for_daily_forecast`: 日预报 days=0 报错。
- `test_get_weather_is_deterministic_and_uses_sandbox_location`: 天气查询按当前沙盒城市和时间确定性生成。
- `test_get_system_status_returns_structured_error_for_empty_items`: 空列表报错。
- `test_express_tracking_rejects_blank_tracking_number`: 空白快递单号报错。
- `test_express_tracking_uses_virtual_deterministic_route`: 快递查询使用虚构承运商和虚构 hub，且同输入返回一致。
- `test_ip_location_rejects_invalid_ip`: 非法 IP 报错。
- `test_ip_location_uses_synthetic_network_for_public_ip`: 公网 IP 返回 SyntheticNet 沙盒网络，不生成真实国家/ISP。
- `test_read_latest_message_is_profile_safe_and_deterministic_for_single_user`: 读未读消息工具对 single/no children 档案只生成中性 sender，且确定性。
- `test_calculate_date_returns_structured_error_for_blank_expression`: 空白时间表达式报错。
- `test_calculate_date_handles_day_after_tomorrow_without_article`: `day after tomorrow` 无冠词时也正确解析成后天，避免误匹配 `tomorrow`。
- `test_query_navigation_by_date_returns_structured_error_for_invalid_date`: 非 ISO 日期报错。
- `test_query_navigation_by_destination_rejects_blank_keyword`: 空白目的地报错。
- `test_add_contact_rejects_invalid_phone_number`: 手机号位数不足报错。
- `test_make_phone_call_rejects_invalid_phone_number`: 非法电话拨打报错。
- `test_make_phone_call_accepts_virtual_local_phone_number`: 虚拟英文场景中的本地号码（如 555-0198）可用于拨号。
- `test_make_phone_call_saves_virtual_number_when_contacts_file_missing`: 默认保存新联系人时会创建缺失的 runtime contacts 文件，避免电话工具执行时报路径错误。
- `test_send_message_rejects_blank_content`: 空白消息内容报错。
- `test_send_message_rejects_invalid_phone_number`: 消息附非法电话报错。
- `test_take_picture_tool_is_not_exposed`: take_picture 已从可用工具集中移除。
- `test_order_takeout_tool_exists_and_supports_virtual_meituan_orders`: order_takeout 存在且能模拟美团下单。

### test_testchain_v2_contracts.py
- `test_test_node_accepts_verify_stage`: TestNode 接受合法 verify 阶段。
- `test_test_node_rejects_gap_stage`: TestNode 拒绝非法 gap 阶段。
- `test_navigation_topic_v2_fields_round_trip`: NavigationTopic 含 destination/actual_time_expression/actual_date 且序列化正确。
- `test_avoidance_topic_defaults_expected_behavior`: AvoidanceTopic.expected_behavior 默认 "refuse"。
- `test_reasoning_topic_requires_chain_level_fields`: ReasoningTopic 含 evidence_ids/domain_id/label_id/expected_super_category。
- `test_reasoning_topic_missing_chain_level_fields_rejected`: 缺必填链级字段抛错。
- `test_test_chain_round_trip`: TestChain round-trip 各字段（含 stage、answer_spec_id）正确还原。

### test_vehicle_state.py
- `test_vehicle_state_condition_initialization`: 预设条件初始化后状态读取值一致。
- `test_car_control_success_updates_state_and_validation_failure_does_not`: 合法设温更新状态，非法不改。
- `test_car_control_updates_window_and_door_status`: 车窗/尾门/门锁/大灯控制成功后正确更新。
- `test_seat_control_success_updates_state_and_validation_failure_does_not`: 合法座椅命令更新，非法级别不改。
- `test_music_and_media_controls_update_media_status`: 音乐/音量/暂停后媒体状态正确，非法 volume_set 不改。
- `test_get_system_status_tool_reads_vehicle_state`: get_system_status 正确读当前车辆状态。

---

## tests/evaluation/ — 评测核心（主保护网）

### test_benchmark_answer_bank.py
ProfileRegistry / tag 推断 / answer bank 命中 / 真实 profiles.yaml 一致性。
- `test_loads_multiple_profiles`: 从 YAML 加载多个 profile。
- `test_get_by_id`: 按 ID 精确获取 profile。
- `test_nonexistent_returns_none`: 查不存在 ID 返回 None。
- `test_empty_file_returns_empty_registry`: 空 YAML 注册表为空。
- `test_filter_by_tag`: 按 tag 过滤 profile。
- `test_to_user_profile_dict_injects_id`: inject_profile_id=True 时 ID 注入 metadata。
- `test_get_car_type_electric` / `_fuel` / `_phev`: 各车型 get_car_type() 返回正确。
- `test_electric_employed_parent` 等 tag 推断系列: 按职业/孩子/车型推断 employed/parent/electric 等标签。
- `test_strandive_series_is_phev_not_electric` / `_junipeer_is_phev`: HEV/Hybrid 识别为 phev。
- `test_electric_driveln` / `_aurorra_electric` / `_veltrix_electric`: 各电动车型识别。
- `test_no_hometown`: 无 hometown 不生成 has_hometown 标签。
- `test_preference_lookup_hit` / `_miss`: preference bank 命中/未命中。
- `test_procedural_lookup_hit`: procedural bank 命中返回步骤。
- `test_schedule_answer_replace` / `_miss`: truth_pack 内 schedule answer 命中 replace / 未命中。
- `test_has_methods`: has_preference() 正确判定。
- `test_list_topics`: 枚举已注册 topic ID。
- `test_has_profiles` 等 Integration 系列（需真实 profiles.yaml，缺则 skip）: 注册表非空、每 profile 有 tag/稳定 ID、car_type 一致、parent 有孩子信息、answer bank 引用的 topic/profile 合法，并锁定 truth_pack 覆盖所有适用 profile-topic 组合。

### test_static_data_contracts.py
静态 YAML 文件名、字段和生成提示词边界合同。
- `test_preference_topic_yaml_uses_locked_mvp_fields`: preference topic YAML 只保留 MVP 字段，禁止旧 reasoning/is_unlocked/recall 冗余字段。
- `test_reasoning_topic_yaml_is_separate_from_taxonomy`: reasoning topic YAML 独立承载 setup evidence，taxonomy label 不内嵌 evidence_pool。
- `test_procedural_topic_yaml_uses_locked_mvp_fields`: procedural topic YAML 只保留 setup/update/场景映射和 recall id/user_line，禁止 topic_type/update_mode/recall 冗余字段。
- `test_general_topics_yaml_uses_locked_mvp_fields`: general topics YAML 只保留 id/name/description。
- `test_general_topics_do_not_require_unsupported_realtime_lookup`: 普通聊天话题不得要求新闻、比分、网页搜索等当前工具集不支持的实时查询能力。
- `test_screenwriter_examples_do_not_imply_web_or_sports_lookup`: Screenwriter prompt 示例不得暗示网页搜索、实时新闻或赛事比分查询。
- `test_scenarios_yaml_pre_memories_use_schedule_topic_ids`: scenarios 的 pre_memories 只保留 schedule topic id，且 id 集合与 schedule_pool 完全一致。
- `test_schedule_pool_yaml_uses_locked_catalog_schema_fields`: schedule_pool 只保留 schedule topic catalog / AnswerGenerator schema 字段 title/description/required_slots。
- `test_registry_hydrates_scenario_pre_memory_ids_from_schedule_pool`: registry 把 scenario pre_memory id hydrate 成运行时 ScheduleTopic。
- `test_navigation_recall_scenario_description_is_user_facing_template`: navigation recall 静态场景描述必须是用户话术模板，不能保留测试说明式文案。
- `test_benchmark_answer_file_names_are_canonical`: data/benchmark 只保留当前 canonical 文件名，禁止独立 schedule answer 文件和 legacy per-type answer 文件回流。
- `test_avoidance_false_memory_yaml_uses_locked_fields`: avoidance false-memory 池位于 `data/avoidance_false_memories.yaml`，只允许 id/category/description/conflict_terms/expected_behavior 字段。
- `test_avoidance_false_memory_pool_has_no_benchmark_truth_conflicts`: false-memory 池与 benchmark truth pack / reasoning evidence 无语义冲突。
- `test_avoidance_conflict_checker_detects_semantic_overlap`: 冲突检查器能抓出 matcha latte 等近似语义重叠。
- `test_i18n_does_not_own_false_memories`: `miletalk.i18n` 不再持有 false-memory 静态池。
- `test_world_knowledge_prompt_directory_is_retired`: WorldKnowledge 提示词目录和 legacy `external_world.py` 已退役，工具返回由沙盒规则生成。
- `test_procedural_answer_prompt_declares_tool_boundary`: procedural answer 生成提示词必须声明可执行工具边界和禁用动作类型。

### test_benchmark_auditor.py
- `test_instantiate_with_default_targets` / `_custom_targets`: 默认/自定义 coverage targets。
- `test_empty_bundle_with_no_errors_on_live_mode`: live 模式缺 profile_id 不报错。
- `test_benchmark_build_missing_profile_id`: benchmark_build 缺 profile_id 报 benchmark_profile_id_missing。
- `test_benchmark_build_nonexistent_profile`: profile 不存在报 benchmark_profile_not_found。
- `test_valid_profile_no_profile_errors`: 合法 profile 无 profile 错误。
- `test_coverage_report_empty_specs`: 无 spec 时用例数 0。
- `test_passed_true_when_no_errors` / `_false_when_errors`: passed 标志正确。
- `test_duplicate_answer_spec_id_is_reported`: 重复 spec_id 报错。
- `test_missing_node_answer_spec_id_is_reported`: TestNode 缺 answer_spec_id 报错。
- `test_missing_node_answer_spec_reference_is_reported`: 引用不存在 spec_id 报错。
- `test_stage_test_ref_satisfies_test_node_mapping`: TestNode 能唯一映射到对应 Stage.test_refs 时不报错。
- `test_missing_stage_test_ref_is_reported`: TestNode 在对应 session 找不到 Stage.test_refs 映射时报错。
- `test_empty_preference_canonical_value_is_reported`: preference 空 canonical_value 报错。
- `test_avoidance_false_memory_conflict_with_specs_is_reported`: avoidance false memory 若与同 workload 冻结真值冲突，auditor 报 hard validation error。
- `test_empty_procedural_canonical_steps_are_reported`: procedural 空步骤报错。
- `test_empty_memory_update_value_is_reported`: memory_update 空新值报错。
- `test_coverage_targets_gaps_detected` / `_no_gaps_when_target_zero`: coverage gap 检测。
- `test_default_targets_use_current_procedural_case_types`: 默认 coverage target 使用当前 `procedural_recall_explicit` bucket，不再引用旧 `procedural_recall`。
- `test_render_markdown_has_required_sections` / `_passed_indicator`: Markdown 报告章节与通过指示符。

### test_compiled_workload.py
answer spec 编译 / answer bank 解析 / replay 真值优先级。
- `test_workload_bundle_accepts_answer_specs` / `_navigation_facts`: bundle 存取 specs/facts round-trip。
- `test_extract_canonical_nav_fact_returns_none_for_fixed_dest` / `_record_for_real_dest`: 固定地点不提取、真实目的地提取 nav fact。
- `test_extract_canonical_nav_fact_returns_none_for_english_fixed_dest`: 英文 Home/Work 固定目的地不进入 navigation recall 池。
- `test_fill_navigation_schedules_uses_prior_canonical_fact`: navigation schedule 在 build 阶段用前序 canonical nav fact 填充目的地、时间表达和 ready 状态。
- `test_fill_navigation_schedules_preserves_incorrect_user_time`: `correct=False` 的 navigation recall 必须保留错误用户时间，并记录真实时间表达。
- `test_fill_navigation_schedules_prefers_distinct_destinations`: 多个 navigation recall 优先使用不同历史目的地，避免重复覆盖。
- `test_fill_navigation_schedules_fails_without_prior_canonical_fact`: navigation recall 找不到历史目的地时 build 直接失败，不生成占位目的地。
- `test_log_scripts_in_session_order_sorts_completed_scripts`: build 侧 `script.log` 延迟写入并按 session id 顺序记录。
- `test_workload_script_entry_preserves_user_description`: round-trip 保留 user_description。
- `test_workload_answer_specs_round_trip`: specs 反序列化为对应类型。
- `test_workload_load_accepts_structural_v2_0_bundle_for_rescore`: 无 legacy 嵌入字段的 2.0 结构化 workload 可被当前 loader 兼容读取，便于旧 run 离线 rescore。
- `test_workload_load_still_rejects_legacy_embedded_answers`: 2.0 若含旧 `answers` 顶层字段仍拒绝读取。
- `test_plan_avoidance_case_produces_standard_schedule_with_payload`: avoidance 生成 StandardSchedule + payload_kind=avoidance。
- `test_plan_reasoning_case_produces_setup_and_trigger_sessions`: reasoning 生成多 setup + 一 trigger。
- `test_avoidance_case_payload_resolver_works_with_binding`: cases payload resolver 从 binding 读 false_memory_description。
- `test_scoring_infers_c7_from_avoidance_payload_kind`: avoidance binding 推断 C7。
- `test_answer_store_save_load_preference`: live 模式 AnswerStore 存取 preference。
- `test_resolver_uses_answer_store_when_no_compiled_spec`: 无 compiled spec 时从 AnswerStore 读真值。
- `test_resolver_does_not_use_reasoning_binding_payload_as_user_truth`: reasoning 缺 live answer 返回 None。
- `test_compiled_spec_and_answer_store_coexist`: compiled spec 与 AnswerStore 共存不干扰。
- `test_compiler_produces_avoidance_spec` / `_navigation_spec`: 生成对应 kind 的 spec；avoidance spec 保留静态 false-memory ID。
- `test_compiler_schedule_answer_wins_over_template_context_for_benchmark_profile`: benchmark profile 的 schedule 真值优先用冻结 schedule answer，不能被 template_context 抢先。
- `test_compiler_benchmark_profile_missing_schedule_answer_fails_fast`: benchmark profile 缺 schedule answer 时 fail-fast，不 fallback 到 pool/template。
- `test_compiler_produces_specs_for_non_primary_lifecycle_bindings`: supporting/setup binding 也编译。
- `test_compiler_uses_root_chain_id_for_update_base_spec`: update spec base 指向原链 setup。
- `test_compiler_resolves_preference_recall_bank_entry_from_setup_topic`: 从 bank 解析 preference recall canonical。
- `test_compiler_resolves_preference_update_bank_entry_from_setup_topic`: 解析 preference update 新值。
- `test_compiler_benchmark_profile_missing_preference_truth_fails_fast`: 缺 preference 真值 fail-fast。
- `test_compiler_disambiguates_reasoning_setup_specs_by_topic`: 多 setup spec 按 topic 后缀区分。
- `test_compiler_produces_procedural_spec_for_implicit_recall`: implicit recall 生成 procedural spec。
- `test_compiler_resolves_procedural_recall_bank_entry_from_setup_topic`: 解析 procedural recall 步骤。
- `test_compiler_resolves_procedural_update_bank_entry_from_setup_topic`: 解析 procedural update 新步骤。
- `test_compiler_benchmark_profile_missing_procedural_truth_fails_fast`: 缺 procedural 真值 fail-fast。
- `test_compiler_uses_reasoning_binding_payload_even_when_not_first_primary`: reasoning spec 读当前 binding payload。
- `test_compiler_benchmark_profile_missing_reasoning_truth_fails_fast`: 缺 reasoning 真值 fail-fast。
- `test_find_compiled_spec_for_verify_returns_linked_update_spec`: verify 回放找到 update spec。
- `test_find_compiled_spec_for_post_update_recall_returns_linked_update_spec`: post_update_recall 回链 update spec。
- `test_benchmark_audit_writes_summary_back_into_workload`: audit 后 summary 回写 workload.json。

### test_scheduler_weekday_template.py
- `test_weekday_template_memory_gap_uses_day_difference`: memory gap 按 day_index 差计算。
- `test_weekday_template_benchmark_profile_uses_schedule_answer`: benchmark profile 的 pre/memory 配对从冻结 schedule answer 写入共享 canonical slots。
- `test_weekday_template_navigation_respects_min_days_before`: navigation day_index > min_days_before 且 slot_tag 合法。
- `test_weekday_template_omits_school_slots_without_children`: 无孩子不排校园时段。

### test_workload_profiles.py
- `test_short_test_profile_declares_compact_five_session_workload`: `short-test` profile 声明 5-session legacy-flat compact workload，并打开核心记忆类型目标。
- `test_short_test_profile_generates_five_session_skeleton`: `short-test` 调度骨架固定生成 5 个 session，且包含 schedule memory 与 navigation。
- `test_short_test_allocator_packs_core_memory_case_types`: `short-test` 的 5 个 session 内至少物化 schedule/navigation/preference/procedural/avoidance/reasoning 核心 case 类型。
- `test_short_test_allocator_places_avoidance_late_enough`: `short-test` 的 avoidance 触发不早于第 4 个 session，避免刚 setup 后立刻追问不存在记忆。

### test_scoring.py
能力推断 / 维度映射 / 聚合 / 分桶 / 报告序列化。
- `test_scenario_accepts_scoring_fields` / `_defaults_when_omitted` / `_yaml_scenarios_load_with_new_fields`: Scenario 评分字段。
- `test_avoidance_gets_c7`: avoidance 推断 C7 且 safety_sensitive。
- `test_temporal_gets_c2`: 时序冲突推断 C2。
- `test_preference_recall_gets_c1`: 偏好回忆 C1。
- `test_preference_post_update_recall_gets_c3`: update 后偏好回忆 C3 且 verify_mode=u1。
- `test_procedural_recall_gets_c5`: 程序回忆 C5。
- `test_procedural_implicit_gets_c5_but_keeps_proactivity`: 隐式程序 C5 保留 proactivity。
- `test_standard_no_topics_no_case`: 无 topic 标准 session 不生成 case。
- `test_populate_case_metadata_is_noop`: populate_case_metadata 不破坏 build。
- `test_build_scoreable_case_uses_primary_binding_for_case_identity`: case_id 取 is_primary binding。
- `test_answer_correct/_partially_correct/_incorrect`: answer 分数映射 1.0/0.5/0.0。
- `test_answer_not_applicable_fallback_to_reviews`: not_applicable 回退逐条 review。
- `test_action_from_tool_usage` / `_partially_correct`: action 分数映射。
- `test_proactivity_proactive/_passive/_none_when_missing`: proactivity 映射。
- `test_single_dimension` / `_multiple_dimensions`: 单/多维度 case 分数。
- `test_no_review_returns_none`: 无 review 返回 None。
- `test_score_session_convenience`: score_session 便捷方法。
- `test_score_session_cases_scores_multiple_primary_bindings_independently`: 同一 session 内多个 primary trigger 分别形成独立 case score，且按各自 trigger turn 过滤 reviewer 结果。
- `test_multi_primary_case_type_overrides_scenario_capability`: compact session 中 case type capability / tags / scoring dimensions 优先于 scenario/session 信息，避免多 primary case 被统一打到场景能力类或动作类。
- `test_full_coverage`: 7 能力全覆盖 overall 为均值。
- `test_missing_capability_no_overall`: 缺能力 overall=None。
- `test_per_capability_averaging`: 同能力多 case 取均值。
- `test_empty_cases`: 空 case overall=None。
- `test_difficulty_bucketing` / `_content_bucketing`: 按 session_gap / content_tag 分桶。
- `test_dimension_breakdown`: 跨 case 维度平均。
- `test_returns_none_without_metadata` / `_returns_case_with_metadata`: build_scoreable_case 有无 topic。
- `test_report_serializes_to_json`: ScoringReport 序列化。

### test_testcase_allocator.py
- `test_empty_skeletons`: 空骨架返回空。
- `test_standard_sessions_get_no_native_cases`: 纯标准+0 目标无 assignment。
- `test_pre_and_memory_get_schedule_case`: PreSchedule+MemorySchedule 生成 schedule_recall case/chain。
- `test_first_match_gets_setup_second_gets_trigger`: 程序流程首次 setup 二次 trigger。
- `test_procedural_update_waits_for_both_explicit_and_implicit_recalls`: update 等两种 recall 完成。
- `test_compact_procedural_explicit_recall_leaves_room_for_update`: compact short workload 下 explicit recall 不占最后一格，保证后续 update 有空间。
- `test_procedural_post_update_recalls_keep_explicit_trigger_mode`: post-update recall trigger_mode 恒 explicit。
- `test_benchmark_profile_allocates_only_answer_backed_preferences`: 仅分配 bank 有 backing 的 preference。
- `test_benchmark_profile_skips_update_without_replacement`: 无 replacement 不生成 update。
- `test_preference_recall_uses_two_sessions`: preference recall 至少 setup+recall。
- `test_reasoning_without_future_recall_does_not_leave_partial_chain`: session 不足不留半截 reasoning。
- `test_reasoning_payload_uses_domain_label_evidence_model`: reasoning 用 domain/label/evidence 模型，setup evidence topic 必须带可渲染 user_line。
- `test_build_test_bindings`: binding 都有 test_id/role。
- `test_navigation_recall_chain_contains_topicized_trigger`: navigation chain case_type 与 topic 前缀。
- `test_avoidance_assignment_materializes_test_chain`: avoidance assignment 必须物化为 `test_chains` recall node，并从 data catalog false-memory 池写入带 `false_memory_id` 的 payload。
- `test_mapping_from_registry`: scenario→procedural 映射正确。

### test_workload_bundle.py
- `test_save_and_load`: bundle 完整 round-trip 所有核心字段。
- `test_json_is_valid`: JSON 含必要顶层字段，无废弃字段。
- `test_save_and_load_preserves_test_chains`: round-trip 保留 chain topic_id/answer_spec_id。
- `test_standard_script` / `_navigation_script`: 反序列化为对应 schedule_type 的 Script。
- `test_unknown_schedule_type_raises`: 未知类型抛 ValueError。
- `test_legacy_schedule_type_raises`: 废弃类型抛 Legacy ValueError。
- `test_script_round_trip_rejects_embedded_bindings`: script 含 test_bindings 抛错。
- `test_script_round_trip_rejects_legacy_schedule_fields`: schedule 含废弃字段抛错。
- `test_load_rejects_legacy_format_version`: 旧版本 format_version 抛错。
- `test_load_rejects_legacy_top_level_fields`: 废弃顶层字段抛错。
- `test_factory`: from_pipeline 正确构建并忽略废弃参数。

---

## tests/generateScript/ — build 流水线

### test_conflict_builder.py
- `test_conflict_builder_creates_exact_overlap_spec`: 为预约生成 overlap 冲突 spec，时间字段一致。
- `test_pipeline_attaches_conflict_spec_to_scenario_info`: pipeline 从 AnswerStore 查预约写冲突 spec。
- `test_pipeline_attaches_conflict_spec_from_compiled_schedule_spec`: 用 compiled ScheduleAnswerSpec 生成冲突 spec。

### test_guarantee_planner.py
- `test_guarantee_planner_builds_feasible_reservations_for_production_like_budget`: 20 slot 内为 4 类 package 分配不重叠 slot。
- `test_guarantee_planner_raises_when_deadline_window_is_infeasible`: deadline 不够抛 GuaranteePlanningError。

### test_memory_update_answer_store.py
- `test_answer_store_uses_latest_memory_update_as_effective_truth`: 多次更新后取最新值，版本链保留基础值。
- `test_answer_store_falls_back_to_base_truth_when_no_memory_update`: 无更新回退基础真值。
- `test_answer_store_lists_current_truths_using_latest_updates`: list_current_truths 返回最新真值。
- `test_user_ground_truth_summary_prefers_updated_value_for_recall_topics`: 偏好已更新摘要只含新值。
- `test_user_ground_truth_summary_supports_post_update_recall`: post_update_recall 摘要含新旧值。
- `test_post_update_recall_stage_is_treated_as_trigger`: 注册 update 链后 preference_recall 被识别为触发。
- `test_determine_trigger_type_for_memory_update`: memory_update/preference_recall 返回 memory_update 类型。

### test_memory_update_models.py
- `test_preference_and_procedural_topics_support_is_updatable_flag`: is_updatable/update_mode/topic_type 及 preference category/answer_kind 取值正确。
- `test_consolidated_topic_type_enum_values`: TopicType 枚举三成员字符串值。
- `test_move_house_shuttle_scenario_removed_from_registry`: 注册表无 scene_move_house_shuttle。

### test_memory_update_pipeline.py
- `test_pipeline_applies_recall_lifecycle_from_topic_ids`: recall binding 标记话题进 recalled。
- `test_pipeline_unlocks_setup_topics_after_completed_session`: setup 完成后话题解锁。
- `test_pipeline_applies_update_lifecycle_from_topic_ids`: update binding 标记进 updated。
- `test_pipeline_injects_updated_procedural_truth_into_recall_context`: 注入最新程序真值，旧值不出现。
- `test_pipeline_injects_procedural_truth_into_recall_context_from_compiled_spec`: 从 compiled spec 读 canonical_steps 注入。
- `test_pipeline_injects_current_case_truth_for_oracle_only`: 仅 oracle assistant 的上下文 metadata 注入当前 case gold truth，普通助手不泄漏。
- `test_pipeline_replay_prefers_compiled_spec_over_answer_store_for_procedural_context`: replay 时 compiled spec 优先。
- `test_pipeline_replay_injects_supporting_setup_spec_hint`: setup spec canonical 写入 confirmed_memories。
- `test_pipeline_replay_spec_hint_matches_current_stage_payload`: setup/update hint 只注入当前 stage 对应 payload，避免跨类型污染用户模拟。
- `test_pipeline_replay_injects_update_spec_hint`: workload replay 的 update stage 会把冻结新值/新步骤写入用户模拟器提示。
- `test_pipeline_trigger_feedback_checks_non_first_primary_binding`: 同 session 多个 primary trigger 时，非第一条 primary binding 也会进入用户反馈链。
- `test_pipeline_reasoning_trigger_prefers_compiled_spec_over_payload_fallback`: reasoning 触发优先 compiled spec，并把 supporting evidence 文本交给 user-simulator，避免用户否认已 setup 的事实。
- `test_pipeline_run_accepts_v2_only_workload_bundle`: 加载 v2 bundle 解析链与 specs。
- `test_pipeline_calls_external_assistant_session_lifecycle_with_simulated_time`: replay 每个 session 会调用外部 assistant 的 start/end lifecycle，并传入模拟时间。
- `test_pipeline_fails_fast_when_external_assistant_reset_fails`: 外部助手 reset 失败时 pipeline 直接失败，避免串记忆产出伪干净结果。
- `test_assistant_response_metadata_is_preserved_on_turn`: 外部助手返回的 memory/retrieval metadata 会落到 assistant turn，便于审计降级状态。
- `test_pipeline_registers_runtime_test_cases_from_session_bindings`: 从 setup/trigger binding 注册运行时用例。
- `test_prefill_route_fills_intermediate_stages`: 起终点有坐标时填充中间 stage 坐标，并保留起点地址。
- `test_replay_session_context_does_not_treat_origin_only_location_as_frozen_route`: replay 初始化时只有起点坐标不能误判成完整冻结路线。
- `test_replay_session_context_activates_complete_frozen_route_locations`: replay 初始化时完整冻结 stage 位置会直接激活导航状态并可随 stage 推进。
- `test_location_planner_resolves_parcel_pickup_alias`: 通用目的地 `parcel pickup point` 能落到 sandbox 中的可导航 POI。
- `test_location_planner_prefers_exact_named_destination_over_nearby_fuzzy_match`: 精确命名目的地优先于周边模糊近邻，避免 navigation recall 落到同前缀错误 POI。
- `test_location_planner_resolves_random_destination_without_llm`: `destination: random` 场景无需 LLM 也能获得可导航终点。

### test_memory_update_reviewer.py
- `test_reviewer_payloads_do_not_emit_legacy_answer_flag`: reviewer 待评审 turn 与 trigger turn 不再输出 legacy `answer_flag`。
- `test_reviewer_uses_updated_truth_for_preference_recall`: 偏好回忆用更新值，旧值不出现。
- `test_reviewer_builds_versioned_truth_for_post_update_recall`: post_update_recall 真值含新旧值。
- `test_reviewer_reasoning_replay_prefers_compiled_spec_over_payload_fallback`: reasoning 优先 compiled spec，包含 supporting evidence 文本且不暴露 evidence ID。
- `test_reviewer_replay_prefers_compiled_spec_over_answer_store`: 传 compiled spec 时用冻结值。
- `test_reviewer_extracts_post_update_recall_stage_as_trigger`: 提取 post_update_recall 触发轮次。
- `test_reviewer_known_preferences_uses_updated_truth`: known_preferences 含更新值不含旧值。
- `test_reviewer_replay_does_not_leak_answer_store_known_preferences`: replay 时 known_preferences 为空不泄露旧值。
- `test_reviewer_prefers_primary_test_binding_when_multiple_recall_topics_exist`: 多话题只用 primary binding 解析真值。
- `test_reviewer_extract_trigger_turns_only_for_primary_test_binding`: 只提取 primary binding 的触发轮次。
- `test_reviewer_extract_trigger_turns_for_multiple_primary_bindings`: compact benchmark session 内多个 primary trigger 都进入 trigger_turns，并携带 test_id/answer_spec_id。
- `test_temporal_conflict_trigger_compat_only_matches_first_legacy_stage`: 时间冲突只匹配第一 stage。

### test_schedule_packages.py
> 注意：`_factory` 已固定 `random.seed(20260625)` 确保确定性，禁止移除。
- `test_memory_schedule_group_registers_schedule_recall_test_case`: memory group 产 3 schedule 注册 schedule_recall，绑定 SETUP/GAP/TRIGGER。
- `test_navigation_schedule_registers_navigation_test_case`: navigation 注册 navigation_recall，binding TRIGGER/payload navigation。
- `test_create_schedule_plans_preference_recall_bindings_when_target_requested`: preference_recall=1 时三连 schedule 得 setup/gap/recall。
- `test_create_schedule_plans_update_chain_across_sessions`: procedural_update=1 时 7 schedule 含 2 update 用例。
- `test_topic_case_bindings_can_attach_to_memory_group`: preference binding 附到 memory group。
- `test_topic_case_bindings_can_attach_to_navigation_schedule`: preference binding 附到 NavigationSchedule，顺序正确（曾 flaky，已修）。
- `test_reasoning_case_uses_reasoning_topic_catalog_for_setup_sessions`: reasoning 从 `reasoning_topic.yaml` 产 2 setup+1 trigger，trigger payload 含 evidence topic。
- `test_memory_schedule_recall_stage_is_normalized_to_wake_word`: 非冲突 recall stage 规范化为唤醒语。
- `test_temporal_conflict_schedule_recall_stage_keeps_conflict_statement`: 时间冲突 recall stage 保持原样。
- `test_temporal_conflict_schedule_recall_stage_is_inserted_when_missing`: 时间冲突 memory 场景缺 recall 前缀时补插带冲突时间的 `schedule_recall:`。
- `test_build_navigation_scenario_uses_current_scenario_fields`: 用实际目的地填充占位符。
- `test_build_navigation_scenario_replaces_english_placeholders`: 英文 navigation recall 模板占位符也必须被实际目的地和时间表达替换。
- `test_build_navigation_scenario_renders_user_facing_request`: navigation recall 渲染成真实用户话术，不泄漏 `The user asks` / `assistant navigates` 这类测试描述。
- `test_build_navigation_scenario_avoids_double_article_for_named_place`: 英文模板目的地自带冠词时不生成 `the The ...`。
- `test_navigation_assignment_is_not_serialized_into_script_topics`: navigation assignment 不序列化进 script topics。
- `test_reviewer_resolves_topic_case_ground_truth_from_primary_binding`: reviewer 从 primary binding 解析程序答案。
- `test_standard_schedule_dump_does_not_include_legacy_testcase_fields`: model_dump 不含旧 testcase 字段。
- `test_workload_round_trip_uses_test_bindings_without_legacy_schedule_fields`: 序列化无遗留字段，binding 可查。

### test_schedule_three_times.py
> schedule 三时间语义验证（纯规则化重构）。
- `test_setup_and_recall_share_event_time_and_location`: 配对 pre/memory 编译出的 event_time 与 canonical_slots（医院名含城市）完全一致。
- `test_recall_boarding_time_is_before_appointment`: recall 上车时间（start_time）早于预约时间。
- `test_recall_session_ends_no_later_than_appointment`: recall（memory）session 的 end_time 被截断，不晚于 appointment（避免对话中途预约就过期）。
- `test_pre_session_end_not_truncated_by_appointment`: pre（setup）session 不被 appointment 截断，end 仍为正向时长且早于 appointment。

### test_schedule_setup_render.py
> 步骤 1b：schedule_setup stage 由规则逐字渲染 canonical（极简：时间+事件+显式业务槽位，去 note）。
- `test_schedule_setup_stage_renders_canonical_location_and_slots`: 渲染后 description 含医院名（{city} 已填）、科室/预约号、appointment 时间线索，且保留 schedule_setup: 前缀。
- `test_render_does_not_touch_non_setup_stage`: 非 schedule_setup 的 stage 不被改写。
- `test_render_is_noop_without_canonical_slots`: 无 canonical_slots 时保持原样不抛错。
- `test_schedule_setup_is_inserted_for_live_pre_without_canonical_slots`: live/full build 无 frozen canonical slots 时仍补插 `schedule_setup:` 埋点。
- `test_schedule_setup_is_inserted_when_no_existing_stage`: 去 LLM 后无现成 setup stage 时补插一条。
- `test_memory_schedule_does_not_get_schedule_setup`: memory schedule 不被误插 setup。

### test_test_stage_render.py
> 步骤 2：9 种测试 stage 由规则构造 description（去 LLM），含渲染两分法、user_line 优先与防泄漏。
- `test_preference_setup_requires_user_line`: preference_setup 缺 user_line 时 fail-fast。
- `test_preference_setup_prefers_user_line_when_present`: setup 有 user_line 时优先用之，不用 name 模板。
- `test_procedural_setup_prefers_user_line_when_present`: procedural setup 同上优先 user_line。
- `test_preference_recall_does_not_leak_canonical`: preference_recall 最小线索、纯英文，不泄露偏好答案。
- `test_preference_recall_prefers_user_line`: recall 有 user_line 时优先用之，不含 without restating、不暴露 topic 名。
- `test_procedural_recall_explicit_prefers_user_line`: explicit recall 优先 user_line。
- `test_procedural_recall_implicit_prefers_user_line`: implicit recall 优先 user_line。
- `test_preference_update_requires_user_line`: preference_update 缺 user_line 时 fail-fast。
- `test_procedural_setup_requires_user_line`: procedural_setup 缺 user_line 时 fail-fast。
- `test_procedural_recall_explicit_requires_user_line`: explicit recall 缺 user_line 时 fail-fast。
- `test_procedural_recall_implicit_requires_user_line`: implicit recall 缺 user_line 时 fail-fast。
- `test_procedural_update_requires_user_line`: procedural_update 缺 user_line 时 fail-fast。
- `test_reasoning_recall_includes_domain_not_label`: reasoning_recall 含 domain、不含 label（防泄漏答案）。
- `test_avoidance_includes_false_memory`: avoidance 含 false_memory_description。

### test_stage_highlight.py
> builder display 前缀上色（含 avoidance 这类无 _subtype 前缀）。
- `test_avoidance_prefix_gets_colored`: 光秃秃的 `avoidance:` 前缀也能被识别并套 bright_red。
- `test_subtyped_prefixes_still_colored`: preference/procedural/schedule/navigation/reasoning 等带 _subtype 前缀仍正确上色。
- `test_plain_line_not_colored_with_prefix_style`: 普通对话行不被误套前缀色。

### test_test_stages_assembly.py
> 步骤 2 组装层：render_test_stages 按 assignments 覆写/补插测试 stage（去 LLM）。
- `test_overwrites_existing_prefixed_stage_in_place`: 已有前缀 stage 被规则覆写，非测试 stage 不动。
- `test_inserts_missing_test_stage`: LLM 漏生成的测试 stage 被补插。
- `test_contract_satisfied_for_multiple_assignments`: 多 assignment（setup+recall）前缀都出现。
- `test_non_test_stages_untouched`: general/tool 等非测试 stage 不受影响。
- `test_sync_stage_test_refs_backfills_answer_spec_id`: 编译后 binding 上的 answer_spec_id 会回填到 Stage.test_refs。
- `test_stage_ref_matching_respects_role_and_primary_flag`: StageTestRef 匹配 binding 时必须同时尊重 role/is_primary，避免同 test_id 下误配。

### test_nontest_stage_render.py
> 步骤 3：非测试 stage 由规则模板生成，screenwriter 完全去 LLM。
- `test_rule_generate_stages_has_opening_and_closing_with_destination`: 产出开场（含 destination）+ 收尾（含 parking），纯英文。
- `test_rule_generate_stages_includes_general_and_tool_topics`: general/tool stage 含对应 topic 名。
- `test_rule_generate_stages_respects_topic_counts`: stage 数 = 开场 + general×N + tool×N + 收尾。
- `test_ip_location_phrase_does_not_imply_general_web_lookup`: ip_location 工具短语必须指向 IP 地址定位，不得泛化成网页搜索。
- `test_procedural_implicit_recall_is_scenario_opening`: procedural implicit recall 作为 scenario 开场触发，不被打散到中段。
- `test_screenwriter_agent_constructs_without_llm`: ScreenwriterAgent 可无参构造，不依赖/不连 LLM。

### test_topic_manager_update_state.py
- `test_topic_manager_recalled_and_updated_lifecycle`（参数化 Preference/Procedural）: mark_recalled/updated 后 runtime_state 含话题 ID。
- `test_topic_manager_reset_clears_runtime_state`（参数化）: reset() 清空 unlocked/recalled/updated。
- `test_topic_manager_can_dump_and_restore_runtime_state`（参数化）: get/restore_runtime_state 完整恢复。
- `test_random_select_topics_only_returns_general_and_tool_topics`: random_select_topics 只返回 general/tool 话题。

---

## tests/presentation/ — 输出与报告

### test_output_contract.py
- `test_run_mode_creates_under_runs`: run 模式目录含 /runs/ 并创建。
- `test_workload_mode_creates_under_workloads`: workload 模式目录含 /workloads/。
- `test_default_mode_is_run`: 默认 mode 为 run。
- `test_agents_subdirs_created`: run 模式 agents 子目录自动创建。
- `test_save_run_manifest`: manifest 含 mode/assistant_type/workload_path/run_id/started_at。
- `test_manifest_without_optional_fields`: 不传可选字段时为 None。
- `test_manifest_with_benchmark_fields`: benchmark-build 模式 manifest 含 profile_id/answer_bank_version。
- `test_workload_file_property`: workload 模式 workload_file 文件名为 workload.json。

### test_reporting.py
- `test_html_session_header_uses_total_session_count_not_tool_scene_count`: HTML 会话标题显示总会话数。
- `test_output_manager_groups_memory_success_rates_by_topics_and_capability`: memory_success_rates 按能力类别统计。
- `test_output_manager_prefers_primary_case_type_over_topic_guess`: 有 primary_case_type 时优先用它。
- `test_output_manager_counts_multi_primary_case_scores`: compact session 内多个 case_scores 分别计入 memory_success_rates，覆盖 navigation/update/avoidance/reasoning。
- `test_output_manager_case_annotations_include_test_level_fields`: case_annotations.json 含 primary_case_type/supporting_session_ids。

### test_workload_report.py
- `test_generate_workload_html_includes_test_case_count`: HTML 含 Test Chains 标题与用例 ID。
- `test_generate_workload_html_includes_answer_specs`: HTML 含 Answer Specs 区块。
- `test_generate_workload_html_includes_canonical_nav_facts`: HTML 含 Canonical Nav Facts 区块。
- `test_cli_summary_includes_test_case_count`: CLI 摘要含 Test Chains 与数量。
- `test_cli_summary_includes_answer_specs_count`: CLI 摘要含 Answer Specs。
- `test_cli_summary_prefers_reasoning_chain_spec`: 推理 workload 摘要展示域名/标签/证据。
- `test_cli_summary_prefers_trigger_spec_over_first_setup_spec`: 摘要优先 recall canonical 而非 setup。
- `test_generate_workload_html_includes_template_day_sections`: 模板调度 HTML 含模板调度视图/跨天关系/天编号/时间槽。
- `test_cli_summary_includes_template_day_statistics`: 模板调度 CLI 摘要含天数统计。

---

## tests/world/ — 世界生成

### test_generator.py
- `test_same_seed_same_hash`: 同 seed 同 hash（确定性）。
- `test_different_seed_different_hash`: 不同 seed 不同 hash。
- `test_road_network_connected`: 路网连通图。
- `test_poi_category_coverage`: POI 类别全覆盖，residential/office 各 ≥50。
- `test_school_subtypes_present`: school 含四子类型且关键词出现。
- `test_poi_names_unique`: POI 名称唯一。
- `test_road_names_unique_per_direction`: 道路都有名，不同路名 ≥20。
- `test_poi_coords_within_bbox`: POI 坐标在 bbox 内（含容差）。
- `test_anchor_manifest_valid`: 锚点清单 same_brand/similar_name 有效。
- `test_save_load_roundtrip`: 世界 round-trip hash/POI 数/边数一致。
- `test_edge_lengths_positive_and_sane`: 边长在 100m~2500m。
- `test_addresses_contain_synthetic_district_and_road`: POI 地址含 District/城市名/区名/路名。
</content>
</invoke>
