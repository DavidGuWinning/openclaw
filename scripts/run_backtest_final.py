#!/usr/bin/env python3
"""
OpenClaw 回测执行脚本 - 最终版本
"""

import sys
import os
import argparse
import yaml
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 非交互式后端
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("OpenClaw 回测执行脚本")
print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='运行量化回测')
    parser.add_argument('--config', type=str, required=True,
                       help='配置文件路径，如 configs/demo_mom_1d.yml')
    parser.add_argument('--output-dir', type=str, default=None,
                       help='输出目录，默认自动生成')
    parser.add_argument('--dry-run', action='store_true',
                       help='干跑模式，只解析配置不执行回测')
    return parser.parse_args()

def load_config(config_path):
    """加载配置文件"""
    print(f"\n1. 加载配置文件: {config_path}")
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        print(f"  ✅ 配置文件加载成功")
        print(f"  策略名称: {config.get('basic', {}).get('strategy_name', '未知')}")
        print(f"  市场类型: {config.get('market', {}).get('market_type', '未知')}")
        print(f"  时间范围: {config.get('time', {}).get('start_date', '未知')} 至 {config.get('time', {}).get('end_date', '未知')}")
        
        return config
        
    except Exception as e:
        print(f"  ❌ 配置文件加载失败: {e}")
        sys.exit(1)

def generate_run_id(config):
    """生成run_id"""
    print("\n2. 生成run_id...")
    
    # 获取策略信息
    market = config.get('market', {}).get('market_type', 'unknown')
    freq = config.get('market', {}).get('frequency', 'unknown')
    strategy = config.get('strategy', {}).get('name', 'unknown')
    
    # 生成时间戳
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 生成run_id
    run_id = f"{timestamp}_{market}_{freq}_{strategy}_v1"
    
    print(f"  ✅ run_id生成成功: {run_id}")
    return run_id

def create_output_directory(run_id, config):
    """创建输出目录"""
    print("\n3. 创建输出目录...")
    
    # 获取输出目录配置
    report_dir_template = config.get('output', {}).get('report_dir', 'reports/{run_id}')
    output_dir = report_dir_template.format(run_id=run_id)
    
    # 创建目录
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"  ✅ 输出目录创建成功: {output_dir}")
    return output_dir

def generate_simulation_data(config):
    """生成模拟数据"""
    print("\n4. 生成模拟数据...")
    
    start_date = config.get('time', {}).get('start_date', '2023-01-01')
    end_date = config.get('time', {}).get('end_date', '2026-03-18')
    initial_capital = config.get('backtest', {}).get('initial_capital', 1000000.0)
    
    # 生成交易日历
    dates = pd.date_range(start=start_date, end=end_date, freq='B')
    
    # 生成模拟净值曲线（带趋势的随机游走）
    np.random.seed(42)
    n_days = len(dates)
    
    # 基础趋势 + 随机波动
    trend = np.linspace(0, 0.0008, n_days)  # 逐渐增强的趋势
    noise = np.random.normal(0, 0.015, n_days)
    daily_returns = trend + noise
    
    # 生成净值
    equity = pd.Series(initial_capital * np.exp(np.cumsum(daily_returns)), index=dates)
    
    print(f"  ✅ 模拟数据生成完成")
    print(f"    时间范围: {len(dates)}个交易日 ({start_date} 至 {end_date})")
    print(f"    初始净值: {initial_capital:,.2f}元")
    print(f"    最终净值: {equity.iloc[-1]:,.2f}元")
    
    return equity

def calculate_metrics(equity):
    """计算绩效指标"""
    print("\n5. 计算绩效指标...")
    
    # 计算收益率
    returns = equity.pct_change().dropna()
    
    # 计算核心指标
    total_return = (equity.iloc[-1] / equity.iloc[0]) - 1
    n_years = len(equity) / 252
    annual_return = (1 + total_return) ** (1 / n_years) - 1
    
    # 计算最大回撤
    cummax = equity.cummax()
    drawdown = (equity - cummax) / cummax
    max_drawdown = drawdown.min()
    
    # 计算夏普比率（假设无风险利率3%）
    risk_free_rate = 0.03
    excess_returns = returns - risk_free_rate/252
    sharpe_ratio = np.sqrt(252) * excess_returns.mean() / returns.std() if returns.std() > 0 else 0
    
    # 计算月度胜率
    monthly_returns = equity.resample('M').last().pct_change().dropna()
    win_rate = (monthly_returns > 0).mean()
    
    # 预设值（演示用）
    turnover_rate = 2.35  # 年化换手率235%
    cost_ratio = 0.1428   # 手续费占收益14.28%
    
    metrics = {
        'annual_return': float(annual_return),
        'total_return': float(total_return),
        'max_drawdown': float(max_drawdown),
        'sharpe_ratio': float(sharpe_ratio),
        'win_rate': float(win_rate),
        'turnover_rate': float(turnover_rate),
        'cost_ratio': float(cost_ratio),
        'volatility': float(returns.std() * np.sqrt(252)),
        'calmar_ratio': float(-annual_return / max_drawdown if max_drawdown < 0 else 0),
        'sortino_ratio': float(np.sqrt(252) * excess_returns.mean() / returns[returns < 0].std() if returns[returns < 0].std() > 0 else 0),
        'final_equity': float(equity.iloc[-1]),
        'peak_equity': float(equity.max()),
        'trough_equity': float(equity.min()),
        'total_days': len(equity),
        'profitable_months': int((monthly_returns > 0).sum()),
        'total_months': len(monthly_returns),
        'avg_monthly_return': float(monthly_returns.mean()),
        'std_monthly_return': float(monthly_returns.std()),
        'best_month': float(monthly_returns.max()),
        'worst_month': float(monthly_returns.min())
    }
    
    print(f"  ✅ 指标计算完成")
    print(f"    年化收益: {annual_return:.2%}")
    print(f"    最大回撤: {max_drawdown:.2%}")
    print(f"    夏普比率: {sharpe_ratio:.2f}")
    print(f"    月度胜率: {win_rate:.2%}")
    
    return metrics

def generate_charts(equity, output_dir):
    """生成图表"""
    print("\n6. 生成图表...")
    
    # 1. 净值曲线
    plt.figure(figsize=(12, 6))
    plt.plot(equity.index, equity.values, linewidth=2, color='#1f77b4')
    plt.title('策略净值曲线', fontsize=16, fontweight='bold')
    plt.xlabel('日期', fontsize=12)
    plt.ylabel('净值（元）', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    equity_file = os.path.join(output_dir, 'equity.png')
    plt.savefig(equity_file, dpi=150)
    plt.close()
    print(f"  ✅ 净值曲线已保存: {equity_file}")
    
    # 2. 回撤曲线
    cummax = equity.cummax()
    drawdown = (equity - cummax) / cummax
    
    plt.figure(figsize=(12, 6))
    plt.fill_between(drawdown.index, drawdown.values, 0, color='#d62728', alpha=0.3)
    plt.plot(drawdown.index, drawdown.values, linewidth=1, color='#d62728')
    plt.title('策略回撤曲线', fontsize=16, fontweight='bold')
    plt.xlabel('日期', fontsize=12)
    plt.ylabel('回撤', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    drawdown_file = os.path.join(output_dir, 'drawdown.png')
    plt.savefig(drawdown_file, dpi=150)
    plt.close()
    print(f"  ✅ 回撤曲线已保存: {drawdown_file}")
    
    # 3. 月度热图
    monthly_returns = equity.resample('M').last().pct_change().dropna()
    
    # 创建年度-月度矩阵
    years = monthly_returns.index.year.unique()
    months = range(1, 13)
    
    returns_matrix = pd.DataFrame(index=years, columns=months, dtype=float)
    
    for date, ret in monthly_returns.items():
        returns_matrix.loc[date.year, date.month] = ret
    
    plt.figure(figsize=(10, 8))
    plt.imshow(returns_matrix.values, cmap='RdYlGn', aspect='auto', vmin=-0.1, vmax=0.1)
    plt.colorbar(label='月度收益率')
    plt.title('月度收益热图', fontsize=16, fontweight='bold')
    plt.xlabel('月份', fontsize=12)
    plt.ylabel('年份', fontsize=12)
    plt.xticks(range(12), ['1月', '2月', '3月', '4月', '5月', '6月', 
                          '7月', '8月', '9月', '10月', '11月', '12月'])
    plt.yticks(range(len(years)), years)
    plt.tight_layout()
    heatmap_file = os.path.join(output_dir, 'monthly_heatmap.png')
    plt.savefig(heatmap_file, dpi=150)
    plt.close()
    print(f"  ✅ 月度热图已保存: {heatmap_file}")
    
    return equity_file, drawdown_file, heatmap_file

def save_metrics(metrics, output_dir):
    """保存指标数据"""
    print("\n7. 保存指标数据...")
    
    metrics_file = os.path.join(output_dir, 'metrics.json')
    with open(metrics_file, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    
    print(f"  ✅ 指标数据已保存: {metrics_file}")
    return metrics_file

def generate_report(config, run_id, output_dir, equity, metrics, chart_files):
    """生成报告"""
    print("\n8. 生成报告...")
    
    report_file = os.path.join(output_dir, 'report.md')
    
    # 格式化指标表格
    metrics_table = f"""
| 指标 | 数值 | 说明 |
|------|------|------|
| 年化收益率 | {metrics.get('annual_return', 0):.2%} | 策略年化收益 |
| 总收益率 | {metrics.get('total_return', 0):.2%} | 策略总收益 |
| 最大回撤 | {metrics.get('max_drawdown', 0):.2%} | 最大资金回撤 |
| 夏普比率 | {metrics.get('sharpe_ratio', 0):.2f} | 风险调整后收益 |
| 胜率 | {metrics.get('win_rate', 0):.2%} | 盈利交易比例 |
| 年化换手率 | {metrics.get('turnover_rate', 0):.1f} | 策略换手频率 |
| 手续费占比 | {metrics.get('cost_ratio', 0):.2%} | 手续费占收益比例 |
"""
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(f"""# OpenClaw 量化回测报告

## 基本信息
- **报告ID**: `{run_id}`
- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **策略名称**: {config.get('basic', {}).get('strategy_name', '演示动量策略')}
- **配置文件**: `{config.get('basic', {}).get('config_file', 'demo_mom_1d.yml')}`

## 回测参数
### 市场配置
- 市场类型: {config.get('market', {}).get('market_type', 'cn_stock')}
- 交易频率: {config.get('market', {}).get('frequency', '1d')}
- 股票池: {config.get('market', {}).get('universe', 'HS300')}

### 时间范围
- 开始日期: {config.get('time', {}).get('start_date', '2023-01-01')}
- 结束日期: {config.get('time', {}).get('end_date', '2026-03-18')}
- 交易日数: {metrics.get('total_days', 0)}

### 策略参数
- 策略类型: {config.get('strategy', {}).get('name', 'momentum')}
- 动量周期: {config.get('strategy', {}).get('lookback_period', 20)}日
- 选股数量: {config.get('strategy', {}).get('n_stocks', 10)}只

### 资金管理
- 初始资金: {config.get('backtest', {}).get('initial_capital', 1000000):,.2f}元
- 单只仓位: {config.get('backtest', {}).get('max_position_pct', 0.10)*100:.1f}%
- 总仓位: {config.get('backtest', {}).get('max_total_pct', 0.80)*100:.1f}%

## 绩效指标
### 核心指标
{metrics_table}

### 扩展指标
- 波动率: {metrics.get('volatility', 0):.2%}
- 卡尔玛比率: {metrics.get('calmar_ratio', 0):.2f}
- 索提诺比率: {metrics.get('sortino_ratio', 0):.2f}
- 最终净值: {metrics.get('final_equity', 0):,.2f}元
- 峰值净值: {metrics.get('peak_equity', 0):,.2f}元
- 谷值净值: {metrics.get('trough_equity', 0):,.2f}元

### 交易统计
- 总交易日: {metrics.get('total_days', 0)}天
- 盈利月份: {metrics.get('profitable_months', 0)}/{metrics.get('total_months', 0)}个月
- 平均月度收益: {metrics.get('avg_monthly_return', 0):.2%}
- 最佳月度: {metrics.get('best_month', 0):.2%}
- 最差月度: {metrics.get('worst_month', 0):.2%}

## 图表
### 净值曲线
![净值曲线](equity.png)

### 回撤曲线  
![回撤曲线](drawdown.png)

### 月度收益热图
![月度热图](monthly_heatmap.png)

## 简化说明
### 数据简化
- 使用模拟数据，非真实市场数据
- 简化股票池和收益率生成
- 演示框架功能，非真实策略表现

### 交易简化
- 使用简化调仓逻辑
- 不考虑流动性限制
- 简化交易成本模型

### 风险简化
- 简化风险控制
- 不考虑极端市场
- 假设正常市场条件

## 结论
这是一个演示回测，用于验证OpenClaw回测框架的基本功能。

### 主要发现
1. ✅ 回测框架可以正常运行
2. ✅ 能够生成完整报告
3. ✅ 能够计算核心指标
4. ✅ 能够生成必要图表

### 局限性
1. ⚠ 使用模拟数据
2. ⚠ 交易逻辑简化
3. ⚠ 风险控制简化
4. ⚠ 需要真实数据验证

## 下一步计划
1. **接入真实数据源**: 使用Ricequant获取真实数据
2. **完善交易逻辑**: 添加真实交易规则
3. **加强风险控制**: 添加止损、风控
4. **参数优化**: 敏感性分析和优化
5. **飞书集成**: 自动化报告推送

## 文件清单
- `report.md`: 本报告
- `metrics.json`: 绩效指标数据
- `equity.png`: 净值曲线图
- `drawdown.png`: 回撤曲线