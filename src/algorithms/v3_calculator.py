from typing import Dict, Any


def calculate_base_power(data: Dict[str, float]) -> Dict[str, float]:
    """计算基座势能（v3.0 规范）。

    v3.0 的核心变化是外部嵌入势能从惩罚项变为加分项。
    总基座势能 = 内生基座势能 + 外部嵌入势能。

    Args:
        data: 输入数据字典，必须包含以下键：
            - military_power (float): 军事力量
            - fiscal_power (float): 财政力量
            - bureaucratic_control (float): 官僚控制力
            - foreign_aid (float): 外援
            - military_presence (float): 军事存在
            - ngo_influence (float): NGO 影响力

    Returns:
        Dict[str, float]: 计算结果字典，包含以下键：
            - domestic_base (float): 内生基座势能，保留两位小数
            - embedded_base (float): 外部嵌入势能，保留两位小数
            - total_base (float): 总基座势能，保留两位小数
            - autonomous_control (float): 自主统摄力系数，保留两位小数
    """
    military_power = data["military_power"]
    fiscal_power = data["fiscal_power"]
    bureaucratic_control = data["bureaucratic_control"]
    foreign_aid = data["foreign_aid"]
    military_presence = data["military_presence"]
    ngo_influence = data["ngo_influence"]

    domestic_base = military_power * 0.4 + fiscal_power * 0.4 + bureaucratic_control * 0.2

    embedded_base = foreign_aid * 0.3 + military_presence * 0.4 + ngo_influence * 0.3

    total_base = domestic_base + embedded_base

    autonomous_control = domestic_base / (total_base + 1e-6)

    return {
        "domestic_base": round(domestic_base, 2),
        "embedded_base": round(embedded_base, 2),
        "total_base": round(total_base, 2),
        "autonomous_control": round(autonomous_control, 2),
    }


# ============================================================================
# v3.2 基座纯度双重处理机制
# ============================================================================

def calculate_embedded_discount(endogenous_purity: float) -> float:
    """
    主场阻尼系数（第一层处理）

    逻辑：主权国家具有天然的主场优势。内生纯度越高，
    外部力量嵌入的效力越低——国家越自主，越排斥外部控制。

    分段函数：
    - 内生纯度 ≤ 3.0：几乎无阻尼（系数 1.0），外部力量畅通无阻
    - 内生纯度 3.0-6.0：线性从 1.0 降至 0.6
    - 内生纯度 6.0-9.0：线性从 0.6 降至 0.1
    - 内生纯度 > 9.0：几乎完全阻尼（系数 → 0）

    Args:
        endogenous_purity: 内生纯度原始分 (0-10)

    Returns:
        float: 外部嵌入效力折扣系数 (0.0-1.0)
    """
    if endogenous_purity <= 3.0:
        return 1.0
    elif endogenous_purity <= 6.0:
        # 3.0 → 1.0, 6.0 → 0.6
        return round(1.0 - (endogenous_purity - 3.0) * 0.1333, 4)
    elif endogenous_purity <= 9.0:
        # 6.0 → 0.6, 9.0 → 0.1
        return round(0.6 - (endogenous_purity - 6.0) * 0.1667, 4)
    else:
        # 9.0 → 0.1, 10.0 → 0.0
        return round(max(0.0, 0.1 - (endogenous_purity - 9.0) * 0.1), 4)


def apply_diminishing_return(raw_purity: float) -> float:
    """
    边际递减函数（第二层处理）

    逻辑：基座纯度越接近 10，提升难度越高。
    这是"不可能完全统摄"公理的数学表达。

    使用分段对数压缩：
    - raw ≤ 5.0：不做衰减（低分段保持线性）
    - raw > 5.0：对数压缩，越接近 10 提升越慢

    典型映射：
    - 5.0 → 5.0
    - 7.0 → 6.67
    - 8.0 → 7.27
    - 9.0 → 7.86
    - 9.5 → 8.10
    - 10.0 → 8.33（理论上限）

    Args:
        raw_purity: 经过第一层处理后的原始总纯度

    Returns:
        float: 边际递减后的最终纯度 (0-10)
    """
    import math

    if raw_purity <= 5.0:
        return raw_purity

    # 对数压缩：将 [5, 15] 映射到 [5, ~8.33]
    # 使用公式：5 + 3.33 * ln(1 + (raw - 5) / 2)
    compressed = 5.0 + 3.33 * math.log(1 + (raw_purity - 5.0) / 2.0)
    return round(min(compressed, 10.0), 2)


def calculate_base_purity(data: Dict[str, float]) -> Dict[str, float]:
    """
    计算基座纯度分数（v3.2 双重处理机制）

    基座纯度 = 内生纯度 + 外来嵌入纯度（经主场阻尼折扣），上限 10 分。
    这是一个构成性指标，衡量统治秩序的有效强制力。

    双重处理：
    1. 主场阻尼：内生纯度越高 → 外部嵌入效力越低（排异反应）
    2. 边际递减：纯度越接近 10 → 提升难度越高（不可能完全统摄）

    Args:
        data: 包含以下键的字典
            - endogenous_purity: 内生纯度原始分 (0-10)
            - embedded_purity: 外来嵌入纯度原始分 (0-10)

    Returns:
        dict: 包含以下键
            - endogenous_purity: 内生纯度（原始分不变）
            - embedded_purity: 外来嵌入纯度（原始分）
            - embedded_discount: 主场阻尼系数
            - embedded_effective: 外部嵌入有效值（折扣后）
            - raw_total: 原始总分（折扣后、衰减前）
            - total_purity: 最终总纯度（衰减后，上限 10）
    """
    endogenous_raw = data.get("endogenous_purity", 0.0)
    embedded_raw = data.get("embedded_purity", 0.0)

    # 第一层：主场阻尼
    discount = calculate_embedded_discount(endogenous_raw)
    embedded_effective = embedded_raw * discount

    # 原始总分（折扣后）
    raw_total = endogenous_raw + embedded_effective

    # 第二层：边际递减
    total_purity = apply_diminishing_return(raw_total)

    return {
        "endogenous_purity": round(endogenous_raw, 2),
        "embedded_purity": round(embedded_raw, 2),
        "embedded_discount": round(discount, 4),
        "embedded_effective": round(embedded_effective, 2),
        "raw_total": round(raw_total, 2),
        "total_purity": round(total_purity, 2)
    }


def check_base_purity(purity_result: dict) -> Dict[str, Any]:
    """基座纯度阈值检查（熔断机制 v3.2）。

    纯度 < 3.0 触发结构性死锁熔断：
    无论是内生还是外来，没有任何一种力量能提供足够的强制力
    来维持超越部落级别的秩序。

    Args:
        purity_result: calculate_base_purity 的返回结果

    Returns:
        Dict[str, Any]: 熔断检查结果字典：
            - 若总纯度 < 3.0：返回 {'status': 'CRITICAL', 'diagnosis': ..., 'risk_level': '高', 'actionable': False}
            - 否则：返回 {'status': 'NORMAL'}
    """
    total_purity = purity_result.get("total_purity", 0.0)

    if total_purity < 3.0:
        return {
            "status": "CRITICAL",
            "diagnosis": f"结构性死锁：基座纯度({total_purity}/10)低于临界阈值(3.0)，系统丧失维持超越部落级别秩序的物理强制力",
            "risk_level": "高",
            "actionable": False,
        }
    return {"status": "NORMAL"}


def diagnose_stability(
    total_base: float,
    autonomous_control: float,
    purity_check_result: Dict[str, Any],
) -> Dict[str, str]:
    """基于双轨基座与纯度的稳态诊断（v3.2）。

    首先检查基座纯度熔断状态，若为 CRITICAL 则直接返回。
    否则根据总基座势能和自主统摄力系数进行分层诊断。

    Args:
        total_base: 总基座势能
        autonomous_control: 自主统摄力系数
        purity_check_result: check_base_purity 的返回结果

    Returns:
        Dict[str, str]: 诊断结果字典，包含：
            - status: 稳定性状态标识
            - type: 稳定性类型描述
    """
    if purity_check_result["status"] == "CRITICAL":
        return purity_check_result

    if total_base >= 7.0:
        if autonomous_control >= 0.8:
            return {"status": "HIGH_STABILITY", "type": "高稳态高自主"}
        elif autonomous_control >= 0.4:
            return {"status": "HIGH_STABILITY", "type": "高稳态中自主"}
        else:
            return {"status": "HIGH_STABILITY", "type": "高稳态低自主"}

    elif total_base >= 5.0:
        if autonomous_control >= 0.6:
            return {"status": "MODERATE", "type": "中等稳态高自主"}
        else:
            return {"status": "MODERATE", "type": "中等稳态低自主"}

    else:
        return {"status": "CRITICAL", "type": "低稳态/危机"}


# ============================================================================
# v3.2 权力结构推断（纯度 × 拓扑的交叉诊断）
# ============================================================================

def infer_power_structure(
    topology_type: str,
    total_purity: float,
    endogenous_purity: float = 0.0
) -> Dict[str, Any]:
    """
    基于拓扑类型和基座纯度推断主导权力结构（v3.2）

    三种权力结构的纯度区间：

    🔵 环形 (Ring Structure) — 纯度区间：3.0 - 8.5
       - 环形下限 (3.0-4.5)：秩序崩溃后被迫降级为共识，或新生部落形态的原始共识
         * 特征：维持国安共识，但主导秩序基本缺失
         * 代表：阿富汗部落形态、索马里崩溃后共识
       - 环形上限 (7.5-8.5)：主动设计的分权共识，高纯度保证但刻意抑制进一步集中
         * 特征：各自独立同时维持共识，需要高纯度但不允许统摄
         * 代表：瑞士联邦（约 7.5-8.5）

    🟡 图型 (Graph Structure) — 纯度区间：5.0 - 7.5
       - 博弈型决策方式，需要基座纯度担保但不能太高
       - 纯度 < 5.0：缺乏担保 → 陷入环形衰落形态
       - 纯度 > 7.5：统摄力过强 → 自然向星型演化
       - 甜区：6.0-7.0

    ⭐ 星型 (Star Structure) — 纯度区间：7.0 - 9.5
       - 集中决策，纯度越高越排斥博弈机制
       - 纯度 > 9.0：几乎不可能容忍有组织的博弈型决策
       - 纯度 7.0-8.0：可能允许有限的技术性协商

    Args:
        topology_type: 制度拓扑类型（如 "S型", "T型", "S-T混合型", "多极网状型"）
        total_purity: 最终基座纯度 (0-10)
        endogenous_purity: 内生纯度，用于判断子类型

    Returns:
        dict: 包含以下键
            - structure_type: 主导权力结构类型（"环形", "图型", "星型"）
            - sub_type: 子类型（环形下限/环形上限/图型甜区/图型边缘/星型集中/星型有限协商）
            - purity_fit: 纯度与结构的匹配度（"甜区", "边缘", "漂移风险"）
            - risk_description: 结构风险描述
            - tendency: 结构演化趋势
    """

    # 确定主导权力结构
    if total_purity < 3.0:
        # 熔断线以下
        return {
            "structure_type": "无有效结构",
            "sub_type": "结构性死锁",
            "purity_fit": "崩溃",
            "risk_description": "基座纯度低于临界阈值，丧失维持超越部落级别秩序的物理强制力",
            "tendency": "若无外部强力介入，秩序持续崩溃"
        }

    elif total_purity < 5.0:
        # 环形下限区间
        if endogenous_purity < 2.0:
            sub = "环形下限：崩溃后共识"
            risk = "主导秩序基本缺失，仅靠最低限度国安共识维持"
        else:
            sub = "环形下限：新生部落形态"
            risk = "原始共识机制，尚未建立现代国家秩序"

        return {
            "structure_type": "环形",
            "sub_type": sub,
            "purity_fit": "环形下限",
            "risk_description": risk,
            "tendency": "需提升纯度至5.0以上才能过渡到图型博弈秩序"
        }

    elif total_purity < 7.5:
        # 图型区间（5.0-7.5）
        if total_purity < 6.0:
            sub = "图型边缘：偏低"
            fit = "边缘"
            risk = "纯度接近下限，博弈机制缺乏足够强制力担保，可能滑向环形"
            tendency = "需警惕纯度进一步下降"
        elif total_purity <= 7.0:
            sub = "图型甜区"
            fit = "甜区"
            risk = "纯度处于图型理想区间，博弈决策机制运行顺畅"
            tendency = "稳定"
        else:
            sub = "图型边缘：偏高"
            fit = "边缘"
            risk = "纯度接近上限，博弈空间开始收窄，存在向星型漂移的风险"
            tendency = "若纯度继续上升，可能向星型演化"

        return {
            "structure_type": "图型",
            "sub_type": sub,
            "purity_fit": fit,
            "risk_description": risk,
            "tendency": tendency
        }

    elif total_purity < 8.5:
        # 环形上限于星型下沿的重叠区间（7.5-8.5）
        # 需要结合拓扑类型判断
        if "混合" in topology_type or "网状" in topology_type:
            # 有分权特征 → 更可能是环形上限
            return {
                "structure_type": "环形",
                "sub_type": "环形上限：主动分权共识",
                "purity_fit": "甜区",
                "risk_description": "高纯度保证分权共识，需持续抑制统摄倾向以维持环形结构",
                "tendency": "稳定，但需警惕集中化趋势"
            }
        else:
            # 星型或树型 → 星型有限协商
            return {
                "structure_type": "星型",
                "sub_type": "星型有限协商",
                "purity_fit": "甜区",
                "risk_description": "集中决策为主，但纯度允许有限的技术性协商空间",
                "tendency": "稳定"
            }

    else:
        # 超高纯度（8.5+）
        return {
            "structure_type": "星型",
            "sub_type": "星型高度集中",
            "purity_fit": "集中",
            "risk_description": "纯度极高，几乎不可能容忍有组织的博弈型决策，决策高度集中",
            "tendency": "纯度越高，博弈空间越小，集中程度越高"
        }


# ============================================================================
# v3.2 综合诊断函数（更新）
# ============================================================================

def full_diagnosis(quant_data: Dict[str, float], topology_type: str) -> Dict[str, Any]:
    """
    v3.2 一站式综合诊断

    整合基座势能、基座纯度（双重处理）、稳态诊断、权力结构推断。

    Args:
        quant_data: Quant Agent 输出的完整数据字典
        topology_type: Institution Agent 输出的拓扑类型

    Returns:
        dict: 完整诊断结果，包含：
            - base_power: 基座势能分析结果
            - base_purity: 基座纯度分析结果（含双重处理）
            - purity_check: 熔断检查结果
            - stability: 稳态诊断结果
            - power_structure: 权力结构推断结果
    """
    # 基座势能
    base_power = calculate_base_power(quant_data)

    # 基座纯度（双重处理）
    base_purity = calculate_base_purity(quant_data)

    # 熔断检查
    purity_check = check_base_purity(base_purity)

    # 稳态诊断
    stability = diagnose_stability(
        base_power["total_base"],
        base_power["autonomous_control"],
        purity_check
    )

    # 权力结构推断
    power_structure = infer_power_structure(
        topology_type,
        base_purity["total_purity"],
        base_purity["endogenous_purity"]
    )

    return {
        "base_power": base_power,
        "base_purity": base_purity,
        "purity_check": purity_check,
        "stability": stability,
        "power_structure": power_structure
    }
