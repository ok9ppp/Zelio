# SKILL · 飞轮入库 SOP（师承心印专属）

> **【母版—分册—回填（全层通用）】** 先查母版 → 有就建分册 → 没有就先补 → **审核** → 回填母版。任何一张表都走这五步，详见 `SKILL-母版分册回填流程.md`。

> 数据缺失 / 不足 / 修正 → 检索 → 结构化 → 医生审核 → 入库（Excel 主表 + 系统库）
> **单格缺数据快速检索**（频次/疗程/价格/证素）→ `SKILL-缺数据检索补全.md`；先填草稿并标「待医生复核」，不绕过 HITL。
> **每次知识库相关改动必须走本流程。先备份，备份目录带日期 + 任务标签。**

---

## 触发条件

1. 缺口清单出现新项（`npm run flywheel -- --scan`）
2. 任何一张已审核表需要补行 / 改值
3. 检索回来的新证据待入库
4. 词典缺词（`node tools/lexicon-gaps.mjs`）

## 四条红线（违反即返工）

| # | 红线 | 原因 |
|---|---|---|
| 1 | **检索结果未经医生审核，绝不进任何库** | 飞轮的 HITL 是产品承诺 |
| 2 | **p=0 不产生评分**（进风险证据区） | 观察到 0 例 ≠ 真零率，曾污染 C1 |
| 3 | **不依赖 Excel 公式缓存值**（从表2 聚合 n/k） | openpyxl 保存会丢缓存，曾让 17 条评分归零 |
| 4 | **写主表用 insert_rows，绝不覆盖注记行** | 注记块在数据行下方 |

## 流程（10 步）

### 0. 备份（必做）

```bash
# 自动备份：日期 + 任务标签，写进目录名
python tools/append-reviewed.py --task "<今天干的活>"   # 脚本内部先备份再写
# 手工备份（不写主表时也要）：
#   robocopy "已审核文件夹" "<workspace>\backup\已审核备份_YYYYMMDD_HHMM_<任务>" /E
```

命名规则：`已审核备份_20261112_1015_飞轮QUE0012-0015入库`。
**没有备份就不动主表。**

### 1. 定位缺口

```bash
npm run flywheel -- --scan      # 缺口按优先级×触发次数排序
npm run gaps -- --list          # 15 项专家回填缺口（另一条路径）
```

### 2. 检索（A6）

```bash
npm run flywheel -- --retrieve --target A1 --dim risk   # PubMed 实查并入队
npm run flywheel -- --queue                              # 看队列
```

检索式在 `src/retrieve.mjs` 的 `buildQuery` 里维护，每个 候选×维度 一条。

### 3. 结构化（助手读摘要，不编造）

- efetch 拉摘要 → 读全文 → 填 `design / result{n,effect} / grade / note`
- 初筛：无关命中标注 `assistantNote` 建议驳回，**不替医生做决定**
- 无发生率但有结论（RR 队列、0/n 研究）→ 走风险证据区，不是评分

### 4. 审核（医生，HITL）

```bash
npm run flywheel -- --approve QUE-0001 --note "理由"
npm run flywheel -- --reject  QUE-0002 --why  "理由"
```

### 5. 入库（promote）

```bash
npm run flywheel -- --promote
```

- efficacy → `evidence.json`（替换 DEMO，标 reviewed）
- risk 有发生率 → `adverse-events.json` + 自动挂接候选 aeTargets
- risk 无发生率 / p=0 → `adverse-events.json.riskEvidence`

### 6. 写入主表 Excel（已审核文件夹）

```bash
python tools/append-reviewed.py --task "<任务标签>"
```

- 表1 不良反应总表：铺开行（A/B/C/G/I/J/K 文本 + F/H 公式按行号复制）
- 表2 文献统计：文献行（Y#F#W# 编号 + L 公式）
- 写后回读校验，不通过不交付
- **疗效证据无处放时留在 evidence.json，不硬塞不良反应表**

### 7. 重跑导入器

```bash
python tools/build_dicts.py     # Excel → JSON（翻译，不加工）
```

### 8. 回归 + 验收

```bash
npm test                         # 61 项，全绿才交付
npm run bench                    # 八层：行为 100% + 质量达标
node tools/lexicon-gaps.mjs      # 词典缺口清单（有词典改动时）
```

### 9. 留痕汇报

- 写入行号 / 编号 / 备份路径 / 校验结果，报给用户
- Excel 留痕：`python tools/export-to-excel.py`

---

## 已踩过的坑（每次改动前扫一遍）

1. **openpyxl 保存丢公式缓存** → 表1 D/E 是"从表2 自动回填"的公式。导入器必须从表2 聚合，禁止依赖缓存值。
2. **insert_rows 不更新引用** → 注记行在数据下方，必须 insert 而不是覆盖。
3. **表1 最后数据行识别** → 按 A 列疗法类别找，不能按 C 列（注记文字会误判）。
4. **p=0 盲区** → 守卫在导入器和 promote 两处都有，永远双保险。
5. **两行表头**（中英文换行）→ loader 取第一行做键名。
6. **L2 筛掉处方区方案** → 处方区（rx）无论证素匹配与否必须陈列，否则夹层患者看不到"旋转手法禁用"。
7. **舌脉重复计权** → 症状只留躯体症状，舌脉走独立通道。
8. **表头键名**：`standard` / `synonyms` / `x_formula` 等取换行前第一行。

## 命令速查

```bash
npm run demo -- --trace          # 九 agent 消息流
npm run bench                    # 单层验收
npm run flywheel -- --scan       # 飞轮：跑批扫缺口
npm run flywheel -- --retrieve --target B3 --dim efficacy
npm run flywheel -- --queue / --approve / --reject / --promote
npm run gaps -- --list / --fill GAP-RISK-A1 --p 0.05 --ae 烫伤 --grade 低危 --confidence low --rationale "..."
npm run extract -- --dir charts/ # 病历抽取 + 缺失直方图
node tools/lexicon-gaps.mjs      # 词典缺词清单
python tools/build_dicts.py      # 已审核表 → JSON
python tools/append-reviewed.py --task "标签"   # 备份+写入主表
python tools/export-to-excel.py  # 飞轮留痕
```
