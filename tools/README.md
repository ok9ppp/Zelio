# tools 说明

> 运行环境：Python 3.11+，依赖 `openpyxl`、`pymupdf`（PDF 解析）。
> 所有脚本均为**单文件**，直接 `python xxx.py` 运行，参数见文件头注释。

---

## 一、文献检索与采集

| 脚本 | 作用 |
|---|---|
| `wf-search.py` | 万方开放平台检索（单次），输出命中数与样例 |
| `wf-harvest.py` | 万方分页批量抓取，存 JSON |
| `wf-download.py` | 下载单篇全文 PDF |
| `wf-fulltext-batch.py` | 批量下载 + 从 PDF 抽取疗程/例数/有效率 |
| `wf-stats-all.py` | 统计抓取结果的有效数据覆盖率 |
| `wf-parse-duohan.py` | 解析结果 → 写入 L5 候选表（示例：多汗） |
| `cnki-mcp.py` | 知网 MCP 客户端（JSON-RPC：initialize → tools/list → tools/call） |

### 用法示例

```bash
export WFDATA_APP_KEY="你的万方appkey"

# 检索（看命中数）
python tools/wf-search.py "$WFDATA_APP_KEY" "多汗 AND 中医" 5

# 批量抓 500 条
python tools/wf-harvest.py "$WFDATA_APP_KEY" \
  "(多汗 OR 自汗 OR 盗汗) AND (中医 OR 中药) AND PublishYear:[2016 TO 2026]" \
  500 out.json

# 下载一篇全文
python tools/wf-download.py "$WFDATA_APP_KEY" <docId> paper.pdf
```

> 万方计费：检索 ¥0.01/次；全文 ¥3/篇。请自行控制用量。

---

## 二、数据导入与建库

| 脚本 | 作用 |
|---|---|
| `import-tj100.py` | 把「100 条」文献表导入 L5 表二 + L2 药物频次（示例：痛经） |
| `analyze-tj100.py` | 分析源表结构、方案分布、字段完整性 |
| `peek-tj100.py` | 快速查看 Excel 表头与前几行 |
| `extract-wf-prices.py` | 从康美页面提取指定药味价格 |
| `find-tj-prices.py` | 在已下载页面里查找痛经用药价格 |
| `build-lit-log.py` | 建「数据收集检索日志」模板 |
| `unify-l1-name.py` | 统一 L1 命名（四诊切片 / 症状收集与结构化） |

---

## 三、精算与排名

| 脚本 | 作用 |
|---|---|
| `l3-calc.py` | 比值法计算（b / F / Z / 比值） |
| `l5-evidence-grade.py` | 为 L5 表二补 OCEBM / GRADE **记录层**两列（不作证据灯门槛） |
| `build-tj-l6.py` | 痛经：流派归并 + 费用 + L6 五维排名（完整示例） |
| `build-duohan-b3.py` | 多汗：L5 + 费用 + L6（含全文疗程合并，完整示例） |
| `l6-fix-missing.py` | 修补 L6 缺失维度 |
| `stats-project.py` | 统计各分册各层数据量 |

> **L4 唯一标准（VIHI）**：`R = Σ(w×p)`，w = 1.0 / 0.0085 / 0.0015，p = CIOMS 中值 0.0005 / 0.005 / 0.05；禁用直接阻断。见 `skills/SKILL-L4安全核对.md`。
> 旧口径（高危 100 / 中危 10 / 低危 1 × 剂量因子 × 儿童系数）的脚本已**废止**并移至 `tools/归档/l4-risk-score.py`，仅作设计史。
> ⚠️ `l4-risk-score.py` 已不在本目录；如需重算风险值，请按 VIHI 公式自行实现（或参考 `skills/SKILL-L4安全核对.md` 的七步流程）。

---

## 四、脚本设计约定

1. **单文件、无配置**：参数走命令行，路径写常量在文件头
2. **幂等**：重复运行结果一致（先删 sheet 再建）
3. **不覆盖原始数据**：只写「生成表」，不动「源表」
4. **缺就写「缺」**：不填 0、不填估算
5. **每个数字带来源**：写入时同步写「来源」列

---

## 五、已知限制

| 限制 | 说明 |
|---|---|
| Windows 控制台 GBK | 脚本打印中文可能乱码，建议输出到文件再读 |
| Excel 被占用 | 保存失败多为文件在 WPS/Excel 中打开，先关闭 |
| 万方限流 | 连续下载会 429，建议间隔 5–8 秒 |
| 知网反爬 | `web_fetch` 被验证码拦；需 MCP 或人工导出 |
