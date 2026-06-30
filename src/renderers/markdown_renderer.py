"""
Markdown 报告渲染器
===================
将 DiagnosisReport Pydantic 对象渲染为格式精美的 Markdown 文档。
纯数据转换层，不涉及任何 Agent 或算法逻辑。
"""
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.models.data_models import DiagnosisReport


def render_to_markdown(report: DiagnosisReport, output_path: Optional[str] = None) -> str:
    """
    将诊断报告渲染为 Markdown 格式字符串，并可选保存到文件。

    Args:
        report: DiagnosisReport Pydantic 对象
        output_path: 输出文件路径（可选），如 "reports/France_20260629.md"

    Returns:
        str: 完整的 Markdown 格式报告字符串
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    bp = report.base_power_analysis
    ia = report.institution_analysis
    sa = report.stability_assessment
    ps = report.power_structure

    purity_section = ""
    if report.calculation_result is not None:
        calc = report.calculation_result
        if hasattr(calc, 'base_purity') and calc.base_purity is not None:
            p = calc.base_purity
            total_purity = getattr(p, 'total_purity', 0.0)
            endogenous_purity = getattr(p, 'endogenous_purity', 0.0)
            embedded_purity = getattr(p, 'embedded_purity', 0.0)
            embedded_discount = getattr(p, 'embedded_discount', 1.0)
            embedded_effective = getattr(p, 'embedded_effective', 0.0)
            raw_total = getattr(p, 'raw_total', 0.0)

            fuse_status = "🔴 已触发 — 结构性死锁" if total_purity < 3.0 else "🟢 未触发"

            fuse_check = ""
            if hasattr(calc, 'purity_check') and calc.purity_check is not None:
                pc = calc.purity_check
                if pc.status == "CRITICAL":
                    fuse_check = f"\n> **熔断诊断**: {getattr(pc, 'diagnosis', '')}\n"

            purity_section = f"""
### 2.2 基座纯度构成

> 基座纯度 = 内生纯度 + 外来嵌入纯度，上限 10 分
> 衡量的是"统治秩序的有效强制力"，而非单纯的力量比例

| 指标 | 数值 | 说明 |
|------|------|------|
| **内生纯度** | {endogenous_purity} / 10 | 内生统治力量的纯粹性和有效性 |
| **外来嵌入纯度** | {embedded_purity} / 10 | 外部力量对秩序的有效支撑力 |
| **总纯度** | {total_purity} / 10 | 统治秩序的综合强制力水平 |

### 2.3 纯度熔断状态

| 检查项 | 状态 |
|--------|------|
| 熔断阈值 | 3.0 |
| 当前纯度 | {total_purity} / 10 |
| 熔断判定 | **{fuse_status}**{fuse_check}

### 2.4 v3.2 双重处理明细

| 处理层 | 指标 | 数值 | 说明 |
|--------|------|------|------|
| **原始输入** | 内生纯度 | {endogenous_purity} / 10 | LLM 直接评分 |
| | 外部嵌入（原始） | {embedded_purity} / 10 | LLM 直接评分 |
| **第一层：主场阻尼** | 阻尼系数 | {embedded_discount} | 内生越高，外部效力越低 |
| | 外部嵌入（有效） | {embedded_effective} / 10 | 原始 × 阻尼系数 |
| | 原始总分 | {raw_total} / 10 | 内生 + 外部有效 |
| **第二层：边际递减** | 最终总纯度 | **{total_purity} / 10** | 对数压缩后 |
"""
        else:
            purity_section = """
### 2.2 基座纯度构成

> 纯度数据暂不可用
"""
    else:
        purity_section = """
### 2.2 基座纯度构成

> 纯度数据暂不可用
"""

    power_nodes = "\n".join(f"- **{node}**" for node in ia.power_nodes) if ia.power_nodes else "- 暂无数据"

    parasitic_status = "⚠️ 检测到寄生性图型网络" if ia.has_parasitic_network else "✅ 未检测到寄生网络"

    risk_warnings = "\n".join(f"{i+1}. {w}" for i, w in enumerate(report.risk_warnings)) if report.risk_warnings else "> 暂无明确风险预警"

    policy_suggestions = "\n".join(f"{i+1}. {s}" for i, s in enumerate(report.policy_suggestions)) if report.policy_suggestions else "> 暂无政策建议"

    stability_status = getattr(sa, 'status', 'N/A') if hasattr(sa, 'status') else 'N/A'
    stability_type = getattr(sa, 'type', 'N/A') if hasattr(sa, 'type') else 'N/A'

    md = f"""# 主权动力学诊断报告：{report.country_name}

> **生成时间**：{now}
> **分析框架**：SD-MAS v3.2
> **模型**：deepseek-chat
> **系统状态**：{stability_status}

---

## 一、执行摘要

{report.executive_summary}

---

## 二、基座势能分析

### 2.1 双轨基座构成

| 指标 | 数值 | 说明 |
|------|------|------|
| **内生基座势能** | {bp.domestic_base} / 10 | 国家自主的强制力基础 |
| **外部嵌入势能** | {bp.embedded_base} / 10 | 外部力量的支撑程度 |
| **总基座势能** | {bp.total_base} / 10 | 内外力量的综合物理基础 |
| **自主统摄力** | {bp.autonomous_control * 100:.1f}% | 内生力量占总基座的比例 |

{purity_section}

---

## 三、制度拓扑分析

### 3.1 权力核心节点

{power_nodes}

### 3.2 拓扑结构

| 属性 | 值 |
|------|-----|
| **拓扑类型** | {ia.topology_type} |
| **寄生网络** | {parasitic_status} |
| **元共识强度** | {ia.meta_consensus_strength} |

---

## 四、稳态评估

| 维度 | 评估 |
|------|------|
| **当前状态** | {stability_status} |
| **分类** | {stability_type} |

---

## 四-二、权力结构推断（v3.2 新增）

> 基于基座纯度 × 制度拓扑的交叉诊断

| 维度 | 评估 |
|------|------|
| **主导结构** | {ps.structure_type} |
| **子类型** | {ps.sub_type} |
| **纯度匹配度** | {ps.purity_fit} |
| **结构风险** | {ps.risk_description} |
| **演化趋势** | {ps.tendency} |

### 结构区间参照

| 结构类型 | 纯度区间 | 决策特征 |
|----------|---------|----------|
| ⭐ 星型 | 7.0 - 9.5 | 集中决策，纯度越高越排斥博弈 |
| 🟡 图型 | 5.0 - 7.5 | 博弈决策，需纯度担保但不能太高 |
| 🔵 环形 | 3.0 - 8.5 | 共识驱动，下限崩溃，上限分权 |

---

## 五、风险预警

{risk_warnings}

---

## 六、政策建议

{policy_suggestions}

---

## 附录：诊断方法论

本报告基于**主权动力学范式**生成，核心理论框架包括：

1. **双轨基座势能**：区分内生基座与外部嵌入基座，外部嵌入是支撑项而非惩罚项
2. **自主统摄力系数**：内生基座 / 总基座，量化国家的自主程度
3. **基座纯度熔断机制**：纯度 < 3.0 时判定为结构性死锁，系统丧失维持超越部落级别秩序的物理强制力
4. **制度拓扑分析**：通过权力节点关系和拓扑类型识别系统稳定性
5. **v3.2 双重处理**：主场阻尼 + 边际递减，更精确地量化统治秩序有效强制力
6. **v3.2 权力结构推断**：纯度 × 拓扑交叉诊断，识别环形/图型/星型结构

---

*本报告由主权动力学多Agent系统 (SD-MAS v3.2) 自动生成*
"""

    if output_path:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(md, encoding="utf-8")

    return md
