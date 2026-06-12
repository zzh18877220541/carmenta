# World 生成器机制、可扩展性边界与词库污染诊断

## 任务

用户连环三问：① world 生成逻辑是什么（"我看着像硬编码的"）；② 为什么这么多重复路名 + "北京 profile 用了西安区名"怎么解决；③ 世界可扩展性边界在哪（24×24 / 1024×1024 可行吗），POI 放置会不会出现"名字含 A 区却不在 A 区"。另要求派 subagent 搜现成虚拟词库。

## 生成机制（不是硬编码）

`miletalk/world/generator.py`（当时 v1.0.0，~680 行）是两段式程序化管线：

- **Stage 1 几何**：12×12 扰动网格路网（间距 700m ± 150m jitter），每 3 条一条主干道（60 vs 40 km/h），6% 随机掉边但保连通；每条命名道路 = 一条网格线（24 条路 → 249 边段）
- **Stage 2 语义**：5 区（中心商务 + 4 象限，按 cell 范围划分）；21 类 POI 按 ZONE_AFFINITY 权重放置；命名 = 词库组合，零 LLM；锚点 manifest（同品牌连锁 CHAIN_PLAN + 6 对相似名小区）
- **确定性**：(city, world_seed, semantic_seed, lexicon, generator_version) → 字节级一致；seed 按城市加盐（`f"{seed}:{slug}:geometry"`）；**词库属于世界版本**，换词库必须 bump generator_version

## 重复区名诊断（纠正此前红队误判）

- "北京 profile 用西安区名"**不是 profile 生成器 bug**：合成北京世界里真有曲江区/德胜街，profiles 内部完全自洽
- 真 bug 是**词库污染 + 池子太小**：zh_lexicon 的 district_stems 只有 ~10 个且含真实地名（曲江/栖霞岭），每城抽 5 → 曲江区出现在 14 城中的 9 城，西安杭州区名集几乎相同
- 解法：词库做大（≥ 城市数×5 且近不相交）+ 全虚构 + 对真实地名表跑碰撞校验。zh 方案设计为 THUOCL 地名表（44,805 条）+ 中国行政区划注册表做 blocklist；后随英文化决策转为 GeoNames / USGS GNIS

## 可扩展性边界

- **词库是第一边界**：路名需 ≥ GRID_LINES×2 个 stem 否则 ValueError（generator.py:322）；POI 命名 300 次重试去重，组合空间不足则 RuntimeError
- 算法边界：`_drop_edges_keep_connected` 是 O(E²)（每掉一边全图 BFS+列表拷贝）；百万节点级 Dijkstra 路由会慢
- **24×24~36×36 现实可行**（词库扩容即可）；1024×1024 = 717km 见方，物理上无意义，不必支持
- subagent 搜虚拟词库结论：**没有现成可复用的虚构地名词库**（奇幻生成器风格不符、真实地名库只能当 blocklist 不能当来源），程序化生成 + blocklist 过滤是正解——这成为后来 en_lexicon 的设计依据

## POI 放置一致性不变量

- POI 的 district / address / name 全部派生自 **edge_district**（按边的中点 cell 指派，generator.py:392-398），三者**必然互相一致**——"名字含 A 区却不在 A 区"在符号层不可能发生
- 唯一例外是几何坐标：POI 落在边上 t∈[0.12,0.88] + 垂直偏移 25-80m，坐标可能跨过区界 ~80m；但没有任何工具从坐标反推区划，所以当前**不可观测**，不构成测试噪声

## 后续

- 词库替换与英文化已于 2026-06-12 执行（见 `agent_log/updates/2026-06-12-1900-english-migration-changelog.md`，en_lexicon district_stems 173 个、跨城重复 0）
- GeoNames/GNIS 碰撞校验仍未做，是 "verified zero-overlap" 论文声明的前置工作
