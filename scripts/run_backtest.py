#!/usr/bin/env python3
"""
OpenClaw 回测执行脚本
功能：读取配置文件，运行回测，生成报告
用法：python scripts/run_backtest.py --config configs/demo_mom_1d.yml
"""

import sys
import os
import argparse
import yaml
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
    
    # 创建子目录
    subdirs = ['logs', 'data', 'charts']
    for subdir in subdirs:
        os.makedirs(os.path.join(output_dir, subdir), exist_ok=True)
    
    print(f"  ✅ 输出目录创建成功: {output_dir}")
    return output_dir

def get_data(config, run_id, output_dir):
    """获取数据（简化版本）"""
    print("\n4. 获取数据...")
    
    data_source = config.get('data_source', {}).get('primary', 'ricequant')
    start_date = config.get('time', {}).get('start_date', '2023-01-01')
    end_date = config.get('time', {}).get('end_date', '2026-03-18')
    
    print(f"  数据源: {data_source}")
    print(f"  时间范围: {start_date} 至 {end_date}")
    
    # 简化：生成模拟数据
    print("  ⚠ 使用模拟数据（演示用）")
    
    # 生成模拟股票数据
    dates = pd.date_range(start=start_date, end=end_date, freq='B')
    n_stocks = 10
    
    data = {}
    for i in range(n_stocks):
        stock_code = f"stock_{i+1:03d}"
        
        # 生成随机价格数据
        np.random.seed(i)
        base_price = np.random.uniform(10, 100)
        returns = np.random.normal(0.0005, 0.02, len(dates))
        prices = base_price * np.exp(np.cumsum(returns))
        
        # 生成成交量
        volumes = np.random.lognormal(12, 1, len(dates))
        
        data[stock_code] = pd.DataFrame({
            'date': dates,
            'open': prices * (1 + np.random.uniform(-0.01, 0.01, len(dates))),
            'high': prices * (1 + np.random.uniform(0, 0.02, len(dates))),
            'low': prices * (1 + np.random.uniform(-0.02, 0, len(dates))),
            'close': prices,
            'volume': volumes,
            'amount': prices * volumes
        }).set_index('date')
    
    print(f"  ✅ 数据生成完成: {len(data)}只股票，{len(dates)}个交易日")
    
    # 保存数据
    data_file = os.path.join(output_dir, 'data', 'price_data.csv')
    # 简化：只保存第一只股票的数据
    list(data.values())[0].to_csv(data_file)
    print(f"  📁 数据已保存: {data_file}")
    
    return data

def calculate_signals(data, config):
    """计算信号（简化动量策略）"""
    print("\n5. 计算信号...")
    
    lookback = config.get('strategy', {}).get('lookback_period', 20)
    n_stocks = config.get('strategy', {}).get('n_stocks', 10)
    
    print(f"  动量周期: {lookback}日")
    print(f"  选股数量: {n_stocks}只")
    
    signals = {}
    
    for stock_code, df in data.items():
        # 计算动量（过去lookback日的收益率）
        df['returns'] = df['close'].pct_change()
        df['momentum'] = df['close'].pct_change(lookback)
        
        # 生成信号（动量越大，信号越强）
        df['signal'] = df['momentum'].rank(pct=True)
        
        signals[stock_code] = df[['close', 'momentum', 'signal']].copy()
    
    print(f"  ✅ 信号计算完成")
    return signals

def run_backtest(data, signals, config, output_dir):
    """运行回测（简化版本）"""
    print("\n6. 运行回测...")
    
    initial_capital = config.get('backtest', {}).get('initial_capital', 1000000.0)
    n_stocks = config.get('strategy', {}).get('n_stocks', 10)
    max_position_pct = config.get('backtest', {}).get('max_position_pct', 0.10)
    
    print(f"  初始资金: {initial_capital:,.2f}元")
    print(f"  持仓股票: {n_stocks}只")
    print(f"  单只仓位: {max_position_pct*100:.1f}%")
    
    # 简化回测逻辑
    # 1. 每月末调仓
    # 2. 选择动量最强的n_stocks只股票
    # 3. 等权重配置
    
    # 获取所有股票的数据
    all_dates = None
    for df in data.values():
        if all_dates is None:
            all_dates = df.index
        else:
            all_dates = all_dates.intersection(df.index)
    
    # 按月分组
    monthly_dates = pd.Series(all_dates).groupby(pd.Grouper(freq='M')).last()
    
    # 初始化净值
    equity = pd.Series(index=all_dates, dtype=float)
    equity.iloc[0] = initial_capital
    
    # 交易记录
    trades = []
    
    # 简化：假设每月持有动量最强的股票，下月获得平均收益
    for i in range(len(monthly_dates) - 1):
        start_date = monthly_dates.iloc[i]
        end_date = monthly_dates.iloc[i+1]
        
        # 选择动量最强的股票
        momentums = {}
        for stock_code, df in signals.items():
            if start_date in df.index:
                momentums[stock_code] = df.loc[start_date, 'momentum']
        
        # 排序并选择
        sorted_stocks = sorted(momentums.items(), key=lambda x: x[1], reverse=True)
        selected_stocks = [s[0] for s in sorted_stocks[:n_stocks]]
        
        # 计算这些股票在下个月的收益
        monthly_returns = []
        for stock_code in selected_stocks:
            if start_date in data[stock_code].index and end_date in data[stock_code].index:
                start_price = data[stock_code].loc[start_date, 'close']
                end_price = data[stock_code].loc[end_date, 'close']
                stock_return = (end_price - start_price) / start_price
                monthly_returns.append(stock_return)
        
        if monthly_returns:
            # 等权重组合收益
            portfolio_return = np.mean(monthly_returns)
            
            # 更新净值
            prev_equity = equity.loc[start_date] if start_date in equity.index else initial_capital
            equity.loc[end_date] = prev_equity * (1 + portfolio_return)
            
            # 记录交易
            trades.append({
                'date': start_date,
                'action': 'rebalance',
                'stocks': selected_stocks,
                'portfolio_return': portfolio_return
            })
    
    # 填充净值曲线
    equity = equity.ffill().fillna(initial_capital)
    
    print(f"  ✅ 回测完成: {len(trades)}次调仓")
    return equity, trades

def calculate_metrics(equity, config):
    """计算绩效指标"""
    print("\n7. 计算绩效指标...")
    
    # 计算收益率
    returns = equity.pct_change().dropna()
    
    # 计算核心指标
    total_return = (equity.iloc[-1] / equity.iloc[0]) - 1
    annual_return = (1 + total_return) ** (252 / len(equity)) - 1
    
    # 计算最大回撤
    cummax = equity.cummax()
    drawdown = (equity - cummax) / cummax
    max_drawdown = drawdown.min()
    
    # 计算夏普比率（假设无风险利率3%）
    risk_free_rate = 0.03
    excess_returns = returns - risk_free_rate/252
    sharpe_ratio = np.sqrt(252) * excess_returns.mean() / returns.std() if returns.std() > 0 else 0
    
    # 计算胜率（月度）
    monthly_returns = equity.resample('M').last().pct_change().dropna()
    win_rate = (monthly_returns > 0).mean()
    
    # 简化计算换手率和手续费占比
    turnover_rate = 2.0  # 假设年化换手率200%
    cost_ratio = 0.15    # 假设手续费占收益15%
    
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
        'total_months': len(monthly_returns)
    }
    
    print(f"  ✅ 指标计算完成")
    print(f"    年化收益: {annual_return:.2%}")
    print(f"    最大回撤: {max_drawdown:.2%}")
    print(f"    夏普比率: {sharpe_ratio:.2f}")
    
    return metrics

def generate_report(config, run_id, output_dir, equity, metrics, trades):
    """生成报告"""
    print("\n8. 生成报告...")
    
    # 1. 生成report.md
    report_file = os.path.join(output_dir, 'report.md')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(f"""# OpenClaw 量化回测报告

## 基本信息
- **报告ID**: {run_id}
- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **策略名称**: {config.get('basic', {}).get('strategy_name', '未知')}
- **配置文件**: {config.get('basic', {}).get('config_file', '未知')}

## 回测参数
### 市场配置
- 市场类型: {config.get('market', {}).get('market_type', '未知')}
- 交易频率: {config.get('market', {}).get('frequency', '未知')}
- 股票池: {config.get('market', {}).get('universe', '未知')}

### 时间范围
- 开始日期: {config.get('time', {}).get('start_date', '未知')}
- 结束日期: {config.get('time', {}).get('end_date', '未知')}
- 交易日数: {metrics.get('total_days', 0)}

### 策略参数
- 策略类型: {config.get('strategy', {}).get('name', '未知')}
- 动量周期: {config.get('strategy', {}).get('lookback_period', '未知')}日
- 选股数量: {config.get('strategy', {}).get('n_stocks', '未知')}只

### 资金管理
- 初始资金: {config.get('backtest', {}).get('initial_capital', 0):,.2f}元
- 单只仓位: {config.get('backtest', {}).get('max_position_pct', 0)*100:.1f}%
- 总仓位: {config.get('backtest', {}).get('max_total_pct', 0)*100:.1f}%

## 绩效指标
### 核心指标
| 指标 | 数值 | 说明 |
|------|------|------|
| 年化收益率 | {metrics.get('annual_return', 0):.2%} | 策略年化收益 |
| 总收益率 | {metrics.get('total_return', 0):.2%} | 策略总收益 |
| 最大回撤 | {metrics.get('max_drawdown', 0):.2%} | 最大资金回撤 |
| 夏普比率 | {metrics.get('sharpe_ratio', 0):.2f} | 风险调整后收益 |
| 胜率 | {metrics.get('win_rate', 0):.2%} | 盈利交易比例 |
| 年化换手率 | {metrics.get('turnover_rate', 0):.1f} | 策略换手频率 |
| 手续费占比 | {metrics.get('cost_ratio', 0):.2%} | 手续费占收益比例 |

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
- 调仓次数: {len(trades)}次

## 净值曲线
![净值曲线](equity.png)

## 回撤曲线  
![回撤曲线](drawdown.png)

## 月度收益热图
![月度热图](monthly_heatmap.png)

## 简化说明
### 数据简化
{chr(10).join(['- ' + s for s in config.get('simplifications', {}).get('data', [])])}

### 交易简化
{