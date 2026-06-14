# GeoNames / GNIS 虚构名碰撞审计

**任务**：对 MileTalk benchmark 14 个虚构英文城市及其生成的区名、路名、POI 名、品牌词做 GeoNames 全球词典 + USGS GNIS 美国地名的精确碰撞校验  
**目的**：支撑 ICLR 2027 论文 "verified zero-overlap" 声明——证明沙盒世界命名与真实地名词典无精确重名，排除预训练污染风险  
**成果**：发现 169 个 blocking 碰撞；"zero-overlap" 声明在当前词库下**不成立**；给出按风险分级的外科手术式替换计划

---

## 调研范围

- 待校验名称：4228 条（brand=86, city=14, district_full=70, district_stem=173, poi_full=3538, road_full=228, road_stem=69, imagery=50）
- 数据源 1：GeoNames allCountries.txt（全球 ~1200 万条地名记录，含 name/asciiname/alternatenames）
- 数据源 2：USGS GNIS DomesticNames_National.txt（美国国内约 250 万条地名）
- 校验脚本：`scripts/check_name_collisions.py`（新建于本次任务）
- 阶段性运行：先跑英语国家子集（GB/IE/CA/AU/NZ/ZA/IN）+ GNIS → 129 碰撞；再跑全球 allCountries + GNIS → 169 碰撞

---

## 关键信息与依据

### 汇总

| 层级 | 碰撞数 | 最强命中 |
|------|--------|---------|
| city | 3 | Wrenfield = US 宾州 Populated Place（P.PPL）★★★ |
| district_stem | 37 | Selby/Hadleigh/Pemberton 均为英国/澳洲真实村镇 |
| road_stem | 42 | Inglewood(68次), Marlow(48次), Dunmore(39次) |
| road_full | 4 | Calder Road, Netherby Road, Pomfret Street, Westbourne Road |
| poi_full | 73 | Cedar Lake(388次), Willow Lake(276次) 等通用英文组合 |
| brand | 11 | Halcyon(13次), Hearthstone(11次), Tidewater(9次) ★★★ |

总计：169 blocking；38 informational（常用意象词，预期存在）

### 城市级详情（最高优先级）

| 城市 | 命中 | feature_class | 风险等级 | profiles.yaml 引用 |
|------|------|--------------|---------|------------------|
| **Wrenfield** | P.PPL US | 真实宾夕法尼亚州居民地 | ★★★ 强 | **8 次** |
| Bramleigh | S.HMSD AU | 澳大利亚农庄 | ★ 弱 | 主城，addresses 含 |
| Thornwick | S.FRM ZA | 南非农场 | ★ 弱 | 8 hometown 城市之一 |
| Sedgemoor | *未命中 city 列* | 仅匹配 "Sedgemoor District"（GB ADM3） | 补充风险 | 0 次 |

> Sedgemoor 精确匹配不命中（bare "Sedgemoor" 在 GeoNames 主名/asciiname 列无 populated-place 级别条目），但历史著名（1685 年塞奇摩尔战役）、Somerset 行政区同名，仍建议替换。

### 品牌级详情（住宅开发商 / 餐厅链等）

Halcyon（美国地名 13 次 P.PPL）、Hearthstone（11 次，含 Hearthstone 小镇）、Tidewater（9 次，北卡/弗吉尼亚地名）、Maplecrest（8 次 P.PPL）均为强命中，需替换。Vantor（1 次 P.PPL FR）、Ravelle（1 次 P.PPL）弱命中。

### POI 层说明

73 条 poi_full 碰撞几乎全部是"通用英文意象词 + 类型词"的组合（Cedar Lake、Willow Park、Wildwood Lake 等），imagery 层 38 个词已归 informational。此类碰撞属于不可避免的语言学事实，真实研究意义低——"Cedar Lake"作为 POI 名在虚构城市语境中不会与宾州真实 Cedar Lake 形成知识复用。

---

## 结论

1. **"zero-overlap" 声明在 city 层级目前不成立**：Wrenfield = 真实美国宾夕法尼亚州居民地，且已被 profiles.yaml 冻结使用 8 次；Sedgemoor 虽不在精确城市命中列表，但历史知名度高，建议一并替换。

2. **词库（district_stem / road_stem / brand）污染面宽但可一次性清除**：37+42+11=90 个词条需替换；生成器的 slug-seed 机制保证原位替换（same list index）不改变其他生成名称。

3. **POI full 碰撞是系统性的，但论文可限定声明范围**：将 "zero-overlap" 声明限制在"城市名/区名复合词/路名复合词"层级，并在论文方法论部分说明 POI 使用 imagery lexicon 合成，与单一真实地名不存在一对一映射。

4. **替换不需要重生成冻结数据**：
   - 城市 display name 改（保留 slug）→ 世界内容字节级不变
   - 词库原位词替换 → 只变涉及该词的 POI/路/区名，其他不变
   - profiles.yaml 是冻结文本，只需同字符串 patch（sed-map）

---

## 分级替换计划

### A 级（必须替换，论文声明依赖）

| 对象 | 当前值 | 建议替换为 | 备注 |
|------|-------|----------|------|
| City display name | Wrenfield | **Fenhollow** / Greyvane / Caldwick（候选均需校验） | profiles.yaml sed-patch；slug 不变，世界内容不变 |
| City display name | Sedgemoor | **Thornholt** / Ashenvale / Morcombe | slug 不变，profiles 无引用，0 成本 |
| brand (developer) | Halcyon | 全新虚构词（如 Valdrest / Corthane） | en_lexicon.yaml 原位替换 |
| brand (developer) | Hearthstone | 全新虚构词（如 Greyspire / Elmfold） | 同上 |
| brand (developer) | Tidewater | 全新虚构词（如 Veldcrest / Brackmore） | 同上 |
| brand (developer) | Maplecrest | 全新虚构词（如 Stonward / Dunholt） | 同上 |

### B 级（建议替换，显著降低审稿风险）

| 对象 | 数量 | 行动 |
|------|------|------|
| district_stem 强命中（P.PPL/P.PPLA） | ~20 个 | 原位替换为无命中的虚构词；顺序不变 |
| road_stem 高频命中（hits≥10） | ~12 个（Inglewood/Marlow/Dunmore/Holloway/Westbourne/Hartwell/Langton/Sefton/Netherby/Ellesmere/Radcliffe/Pomfret） | 同上 |
| brand 弱命中（Vantor/Ravelle/Edenhall/Saltwick/Welborne/Wharfside/Verdant） | 7 个 | 优先替换，但弱命中（farm/facility）审稿疑问小 |

### C 级（可接受保留，附声明）

- City Bramleigh（S.HMSD AU 农庄，极弱）、Thornwick（S.FRM ZA 农场，极弱）：保留并在 paper 注脚说明 feature_code=HMSD/FRM 非 populated place。
- poi_full 碰撞（73 个）：论文中限定 zero-overlap 声明范围至城市/区/路层，不覆盖 POI。

### 替换执行要点

- 每个替换候选必须用同脚本重跑确认无命中
- 词库原位替换后需重生成世界数据、验证 hash，并 bump GENERATOR_VERSION（2.0.0 → 2.1.0 或 2.0.1）
- profiles.yaml / schedule_answer_pool.yaml 做相同字符串替换（python str.replace map 即可，冻结文件不重跑 LLM）
- 此为下一步 **实现任务**，与本次调研分离记录

---

## 可借鉴点

- 碰撞校验脚本 `scripts/check_name_collisions.py` 已完整落盘，参数化可复用于替换验证
- GeoNames allCountries.txt 已修复缓存于 `/tmp/gazetteers/`（建议移入项目外持久化目录）
- 生成器 slug-seed 机制使 display-name / 词库原位替换零副作用，极低替换成本
- "限定声明范围至结构命名层（城市/区/路）" 是保守且可辩护的论文策略

---

## 风险或不确定项

1. 替换候选本身需二次校验，可能出现"换了还中"；准备 2-3 个候选词轮换
2. profiles.yaml 已冻结，字符串 patch 需 QC 确认无误替；Wrenfield 出现 8 次，需全部替换
3. Bramleigh 是 profiles 中的主城地址，如最终决定替换 city display name，profiles patch 量更大（主城 addresses 含大量"X, Bramleigh"）
4. GENERATOR_VERSION 变动会使 world_meta.json content_hash 不同，需同步更新文档/声明中的版本号
5. allCountries.zip 自组装文件在 `/tmp/` 中，下次需要时考虑持久化
