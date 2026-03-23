# OpenClaw 量化研究平台

## 项目概述
OpenClaw量化研究平台是一个专业、可复现、可追溯的量化交易研究系统。平台遵循严格的军规，确保所有研究过程透明、结果可验证。

## 核心特性
- **可复现性**：所有实验由配置文件驱动，确保结果可复现
- **可追溯性**：每个实验都有唯一的run_id和完整记录
- **可迭代性**：研究日志自动累积，便于知识沉淀
- **自动化交付**：一键生成报告并推送至飞书

## 目录结构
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

## 快速开始
1. 安装依赖：`pip install -r requirements.txt`
2. 运行演示回测：`python scripts/run_backtest.py --config configs/demo_mom_1d.yml`
3. 查看报告：`reports/<run_id>/report.md`

## 军规要求
所有研究必须遵守 `OPERATING_RULES.md` 中的军规，包括：
- 禁止只汇报文件名
- 每次实验必须有run_id
- 每次运行必须输出"四件套"
- 每次回测必须由config驱动
- 每次执行完成必须做"三连交付"

## 数据源
- 主要数据源：RiceQuant、baostock、akshare
- 市场：A股、期货
- 频率：日频、小时频

## 开发团队
- 项目负责人：用户983848
- 量化研究助理：OpenClaw AI
- 版本控制：GitHub (DavidGuWinning/openclaw)

## 许可证
私有项目，仅供内部研究使用

---
**最后更新**：2026-03-12
**版本**：v1.0.0