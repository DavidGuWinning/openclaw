# OpenClaw 量化研究军规

## 0. 总军规（必须遵守）

### 0.1 禁止只汇报"文件名"
任何产物必须满足至少一种可访问方式：
- 飞书消息中直接可读（文本/表格/分段）
- 或提供 GitHub **可点击 permalink**（report.md / png / metrics.json）
- 或提供可点击网页链接（GitHub Pages 或服务器静态链接）

### 0.2 每一次实验必须有 run_id
- run_id 格式：`YYYYMMDD_HHMMSS_<market>_<freq>_<strategy>`
- 示例：`20260312_180501_cn_stock_1d_mom_v1`

### 0.3 每次运行必须输出"四件套"（缺一不可）
- `report.md`
- `metrics.json`
- `equity.png`
- `drawdown.png`
- `monthly_heatmap.png`
输出目录：`reports/<run_id>/`

### 0.4 每次回测必须由 config 驱动
- 禁止"口头跑一下"
- 必须存在 `configs/<something>.yml`

### 0.5 每次执行完成必须做"三连交付"
- 生成产物到 `reports/<run_id>/`
- push 到 GitHub（main 或 feature 分支再合并均可）
- 飞书推送：指标摘要 + report 链接 + 3张图链接（都必须可点开）

---

## 1. 仓库骨架规范

### 1.1 目录结构（必须）
```
openclaw/
├── src/           # 核心源代码
├── scripts/       # 可执行脚本
├── configs/       # 配置文件
├── reports/       # 实验报告
├── docs/          # 文档
├── data/          # 本地数据缓存（.gitignore）
└── tests/         # 测试代码
```

### 1.2 必需文件
- `README.md`：项目概述
- `PROJECT_BRIEF.md`：项目详细说明
- `DATA_CATALOG.yml`：数据源目录
- `RESEARCH_LOG.md`：研究日志
- `OPERATING_RULES.md`：本文件
- `.gitignore`：忽略文件
- `pyproject.toml` 或 `requirements.txt`：依赖管理

---

## 2. 回测执行规范

### 2.1 配置文件要求
- 必须使用YAML格式
- 必须包含完整参数说明
- 必须包含数据源、市场、频率、时间范围
- 必须包含手续费、滑点、撮合规则

### 2.2 脚本执行规范
- 必须支持命令行参数
- 必须生成run_id
- 必须输出到指定目录
- 必须记录执行日志

### 2.3 报告生成规范
- report.md 必须包含：参数、假设、结果、结论、下一步
- metrics.json 必须包含：年化收益、最大回撤、夏普比率、胜率、换手率、手续费占比
- 图表必须清晰可读，包含必要标注

---

## 3. 飞书交付规范

### 3.1 消息格式要求
```
【OpenClaw量化研究】
实验ID: <run_id>
执行时间: <timestamp>

📊 关键指标:
- 年化收益: XX.XX%
- 最大回撤: XX.XX%
- 夏普比率: X.XX
- 胜率: XX.XX%
- 换手率: XX.XX%
- 手续费占比: X.XX%

📁 报告链接:
- 详细报告: <report.md permalink>
- 净值曲线: <equity.png permalink>
- 回撤曲线: <drawdown.png permalink>
- 月度热图: <monthly_heatmap.png permalink>

🔍 研究日志: <RESEARCH_LOG.md permalink>
```

### 3.2 链接要求
- 所有链接必须可点击
- GitHub链接必须是permalink（永久链接）
- 图片必须可直接查看

---

## 4. 研究日志规范

### 4.1 日志格式
每个run必须新增一段，模板：
```
- run_id: <run_id>
- config: <config_file>
- data_source: <data_source>
- assumptions: <assumptions>
- results: <key_results>
- issues/risks: <issues>
- next_steps: <next_steps>
- report_link: <permalink>
```

### 4.2 自动记录
- `scripts/run_backtest.py` 在成功结束后必须自动追加日志
- 日志内容必须包含report的permalink

---

## 5. 日报机制规范

### 5.1 日报时间
- 北京时间 18:00 准时发送
- 通过飞书webhook推送

### 5.2 日报内容
- 今天是否跑了实验（run_id列表）
- 数据更新状态
- 失败与原因（若失败）
- 明天计划 TOP3

### 5.3 技术实现
- cron或systemd timer触发
- 生成 `reports/daily/YYYYMMDD.md`
- 飞书发送摘要 + daily md的链接

---

## 6. 质量门禁

### 6.1 测试要求
- pytest冒烟测试：至少跑一个最小样本回测
- 数据质量校验：缺失、重复、时间戳单调、价格非正
- 防未来函数：明确 `asof` 对齐

### 6.2 代码质量
- 必须通过代码格式化检查
- 必须通过静态类型检查（如mypy）
- 必须通过单元测试

---

## 7. 验收标准

### 必须满足：
1. GitHub main有commit，包含骨架文件
2. 能运行demo backtest，生成reports/<run_id>/
3. 飞书消息中能点开report.md和3张图
4. RESEARCH_LOG.md自动累积
5. 每天18:00日报

### 失败即视为未完成：
- 任何"只说做了"的反馈
- 任何"只给文件名"的反馈
- 任何"链接打不开"的反馈

---

## 8. 修订记录

| 版本 | 日期 | 修订内容 | 修订人 |
|------|------|----------|--------|
| v1.0 | 2026-03-12 | 初始版本 | OpenClaw |

---
**最后更新**：2026-03-12
**生效日期**：2026-03-12