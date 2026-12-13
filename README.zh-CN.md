# FarmOpsKit

[English](README.md) | 中文

这是一个学习项目。目标是练习 **感知 → 决策 → 执行 → 验证 → 治理** 的完整闭环，而不是为了刷取应用内奖励。

## 安全边界

- 默认只读（`config/settings.yaml` 中 `dry_run: true`）。真正的点击需要显式传入 `--live` 参数。
- 不处理验证码：一旦检测到就停止运行，交回人工处理。
- 不执行下单、加购、关注、邀请、授权、支付类动作。
- 只使用不重要的账号。`runs/` 和 fixture 截图已加入 gitignore。

本项目不鼓励违反任何应用的用户协议。它只作为工程练习存在；请保持低频运行，遇到任何验证提示立即停止。

## 目录结构

- `config/rules.yaml` —— 有序的任务分类规则，首条命中即停，未命中的任务一律跳过。
- `config/settings.yaml` —— 预算、上限和安全开关。
- `src/farmops/device/` —— `DeviceAdapter` 协议，以及 `uiautomator2` 和回放两种实现。
- `scripts/record_fixture.py` —— 把当前页面录制成 XML + 截图 + 元数据，全程不点击。

## 安装

```bash
python3 -m pip install -e .
python3 -m pip install -e '.[device]'   # 仅在连接真机时需要
python3 -m pip install -e '.[test]'
```

## 用法

```bash
# 回放已录制的 fixture（不需要设备，也不会点击）
PYTHONPATH=src python3 -m farmops.cli --fixture fixtures/farm_list --rounds 2

# 录制 fixture：先手动导航到目标页面，再执行（只读）
python3 scripts/record_fixture.py --name farm_list

# 连接真机，默认仍是只读（不点击）
PYTHONPATH=src python3 -m farmops.cli --serial <serial> --rounds 3

# 显式开启真实点击
PYTHONPATH=src python3 -m farmops.cli --serial <serial> --live --rounds 1
```

## 阶段进度

| 阶段 | 状态 | 内容 |
|---|---|---|
| 0 | 完成 | 项目骨架、配置、设备适配层、只读 fixture 录制脚本 |
| 1 | 完成 | 离线 XML 解析、任务扫描、规则分类及基于 fixture 的测试 |
| 2 | 代码完成 | 编排器 + CLI 回放模式；真机验证待进行 |
| 3 | 完成 | 单一浏览任务执行器 + 数字锚点验证 |
| 4 | 完成 | 预算、黑名单、验证码熔断及运行报告 |
| 5 | 代码完成 | 支付宝入口适配 + OCR 兜底；入口标记待真机校准 |
