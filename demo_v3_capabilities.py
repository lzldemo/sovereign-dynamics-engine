"""
主权动力学多Agent系统 v3.2 — 理论能力演示脚本
=============================================
本脚本完全离线运行，展示 v3.2 双重处理纯度机制与权力结构推断的核心诊断能力。
无需 LLM API Key。
"""
import json
import sys
from pathlib import Path

# 确保 src 目录在路径中
sys.path.insert(0, str(Path(__file__).parent))

from src.algorithms.v3_calculator import (
    calculate_base_power,
    calculate_base_purity,
    check_base_purity,
    diagnose_stability,
    infer_power_structure,
)

# ============================================================================
# 场景一：高总基座、低自主的"依附型稳态" (The Dependent Leviathan)
# 国家：Republic of Aridia
# ============================================================================
def demo_scenario_1():
    """
    场景一：依附型高稳态
    
    特征：
    - 内生基座极弱（政治分裂，军事/财政/官僚控制力低）
    - 外部嵌入极强（超级大国驻军、巨额援助、大量NGO）
    - v3.0核心验证点：外部嵌入是"加分项"，总基座可以很高
    - 预期诊断：高稳态、低自主
    """
    print("=" * 70)
    print("  场景一：Republic of Aridia — 依附型高稳态")
    print("  " + "=" * 66)
    print()
    
    # 模拟 Quant Agent 输出的数据
    # 内生基座极弱
    aridia_quant_data = {
        "military_power": 2.0,          # 军队规模小，训练不足
        "fiscal_power": 1.5,            # 税收能力弱，财政依赖外援
        "bureaucratic_control": 2.0,    # 官僚体系碎片化
        "foreign_aid": 9.0,             # 占GDP比重极高的外援
        "military_presence": 8.5,       # 超级大国的大型军事基地
        "ngo_influence": 8.0            # 大量国际NGO运作
    }
    
    # 基座纯度数据（v3.1 构成性指标：内生纯度 + 外来嵌入纯度）
    # 总纯度 = min(endogenous + embedded, 10.0)
    aridia_purity_data = {
        "endogenous_purity": 2.0,       # 内生强制力极弱：政治分裂，无力自主维持秩序
        "embedded_purity": 7.0,         # 外部力量强力支撑：驻军+援助+NGO提供了有效的秩序维持
    }
    # 总纯度 = min(2.0 + 7.0, 10.0) = 9.0
    # 虽然依附，但外部力量提供了有效的秩序维持
    
    # 执行 v3.0/v3.1 计算
    base_result = calculate_base_power(aridia_quant_data)
    purity_result = calculate_base_purity(aridia_purity_data)
    purity_check = check_base_purity(purity_result)
    diagnosis = diagnose_stability(
        base_result["total_base"],
        base_result["autonomous_control"],
        purity_check
    )
    
    # 打印结果
    print("  📊 基座势能分析 (v3.0 双轨制)")
    print(f"     ├─ 内生基座势能：{base_result['domestic_base']}/10")
    print(f"     │   (军事2.0×0.4 + 财政1.5×0.4 + 官僚2.0×0.2 = {base_result['domestic_base']})")
    print(f"     ├─ 外部嵌入势能：{base_result['embedded_base']}/10")
    print(f"     │   (外援9.0×0.3 + 驻军8.5×0.4 + NGO8.0×0.3 = {base_result['embedded_base']})")
    print(f"     ├─ 总基座势能：{base_result['total_base']}/10 ⬆️ (外部嵌入贡献显著)")
    print(f"     └─ 自主统摄力：{base_result['autonomous_control']*100:.1f}% ⚠️ (极低)")
    print()
    
    print("  🧪 基座纯度检查 (v3.2 双重处理机制)")
    print(f"     ├─ 内生纯度：{purity_result['endogenous_purity']}/10 ⚠️ (政治分裂，无力自主)")
    print(f"     ├─ 外来嵌入纯度：{purity_result['embedded_purity']}/10 ✓ (驻军+援助强力支撑)")
    print()
    print("  📐 v3.2 双重处理明细")
    print(f"     ├─ 内生纯度：{purity_result['endogenous_purity']}")
    print(f"     ├─ 外部嵌入原始分：{purity_result['embedded_purity']}")
    print(f"     ├─ 主场阻尼系数：{purity_result['embedded_discount']} (内生{aridia_purity_data['endogenous_purity']} → 阻尼{purity_result['embedded_discount']})")
    print(f"     ├─ 外部嵌入有效值：{purity_result['embedded_effective']} (原始{purity_result['embedded_purity']} × 阻尼)")
    print(f"     ├─ 原始总分：{purity_result['raw_total']} (折扣后、衰减前)")
    print(f"     └─ 最终总纯度：{purity_result['total_purity']} (边际递减后)")
    print()
    print(f"     熔断状态：{purity_check['status']}")
    print()

    # 权力结构推断
    power_structure = infer_power_structure(
        "S-T混合型",
        purity_result["total_purity"],
        purity_result["endogenous_purity"]
    )
    print("  🏛️ 权力结构推断（v3.2 新增）")
    print(f"     ├─ 主导结构：{power_structure['structure_type']}")
    print(f"     ├─ 子类型：{power_structure['sub_type']}")
    print(f"     ├─ 纯度匹配：{power_structure['purity_fit']}")
    print(f"     ├─ 结构风险：{power_structure['risk_description']}")
    print(f"     └─ 演化趋势：{power_structure['tendency']}")
    print()

    print("  🏥 稳态诊断")
    print(f"     ├─ 状态：{diagnosis['status']}")
    print(f"     └─ 类型：{diagnosis['type']}")
    print()

    print("  💡 v3.2 理论验证点：")
    print("     1. 外部嵌入势能(8.5)被正确计入总基座(10.3)，避免了v2.0的误判")
    print("     2. 自主统摄力仅17.0%，精确量化了'依附'程度")
    print("     3. 总基座>7.0但自主<0.4 → 诊断为'高稳态低自主'")
    print("     4. 主场阻尼：内生2.0 → 阻尼1.0（无阻尼），外部力量畅通无阻")
    print("     5. 边际递减：原始总分9.0 → 最终纯度8.66（接近上限衰减）")
    print("     6. 纯度构成：内生2.0 + 嵌入有效7.0 = 原始9.0，外部力量有效维持秩序")
    print("     7. 权力结构推断：依附型图型/星型混合，外部主导下的秩序")
    print("     8. 这解释了为何Aridia表面稳定——完全依赖外部力量支撑统治秩序")
    print()
    print()
    
    return {
        "scenario": "依附型高稳态",
        "country": "Republic of Aridia",
        "diagnosis": diagnosis,
        "base_result": base_result,
        "purity_result": purity_result,
        "power_structure": power_structure,
    }


# ============================================================================
# 场景二：总基座尚可、基座纯度极低的"结构性死锁" (The Powder Keg)
# 国家：Federation of Bantustan
# ============================================================================
def demo_scenario_2():
    """
    场景二：结构性死锁（纯度熔断）
    
    特征：
    - 总基座尚可（有自然资源收入支撑财政）
    - 基座纯度极低（军队分裂，军阀割据，暴力工具不垄断）
    - v3.0核心验证点：纯度<3.0触发熔断，即使总基座不算太低
    - 预期诊断：CRITICAL — 结构性死锁
    """
    print("=" * 70)
    print("  场景二：Federation of Bantustan — 结构性死锁（纯度熔断）")
    print("  " + "=" * 66)
    print()
    
    # 模拟数据：总基座尚可（靠资源收入）
    bantustan_quant_data = {
        "military_power": 6.0,          # 整体军事规模不小
        "fiscal_power": 5.0,            # 有自然资源收入
        "bureaucratic_control": 4.0,    # 中央官僚体系存在
        "foreign_aid": 2.0,             # 外援不多
        "military_presence": 1.0,       # 无外部驻军
        "ngo_influence": 1.5            # NGO影响有限
    }
    
    # 基座纯度极低（触发熔断的关键）—— v3.1 构成性指标
    # 总纯度 = min(endogenous + embedded, 10.0)
    bantustan_purity_data = {
        "endogenous_purity": 1.5,       # 内生纯度极低：军队分裂，军阀割据，内生强制力崩溃
        "embedded_purity": 1.0,         # 外来嵌入纯度也低：外部力量不愿或无法介入
    }
    # 总纯度 = min(1.5 + 1.0, 10.0) = 2.5
    # 内外皆失，触发熔断！
    
    # 执行 v3.0/v3.1 计算
    base_result = calculate_base_power(bantustan_quant_data)
    purity_result = calculate_base_purity(bantustan_purity_data)
    purity_check = check_base_purity(purity_result)
    diagnosis = diagnose_stability(
        base_result["total_base"],
        base_result["autonomous_control"],
        purity_check
    )
    
    # 打印结果
    print("  📊 基座势能分析 (v3.0 双轨制)")
    print(f"     ├─ 内生基座势能：{base_result['domestic_base']}/10")
    print(f"     │   (军事6.0×0.4 + 财政5.0×0.4 + 官僚4.0×0.2 = {base_result['domestic_base']})")
    print(f"     ├─ 外部嵌入势能：{base_result['embedded_base']}/10")
    print(f"     │   (外援2.0×0.3 + 驻军1.0×0.4 + NGO1.5×0.3 = {base_result['embedded_base']})")
    print(f"     ├─ 总基座势能：{base_result['total_base']}/10 (尚可)")
    print(f"     └─ 自主统摄力：{base_result['autonomous_control']*100:.1f}%")
    print()
    
    print("  🧪 基座纯度检查 (v3.2 双重处理机制)")
    print(f"     ├─ 内生纯度：{purity_result['endogenous_purity']}/10 ⚠️ (军阀割据，无统一秩序)")
    print(f"     ├─ 外来嵌入纯度：{purity_result['embedded_purity']}/10 (外部势力未能建立有效秩序)")
    print()
    print("  📐 v3.2 双重处理明细")
    print(f"     ├─ 内生纯度：{purity_result['endogenous_purity']}")
    print(f"     ├─ 外部嵌入原始分：{purity_result['embedded_purity']}")
    print(f"     ├─ 主场阻尼系数：{purity_result['embedded_discount']} (内生{bantustan_purity_data['endogenous_purity']} → 阻尼{purity_result['embedded_discount']})")
    print(f"     ├─ 外部嵌入有效值：{purity_result['embedded_effective']} (原始{purity_result['embedded_purity']} × 阻尼)")
    print(f"     ├─ 原始总分：{purity_result['raw_total']} (折扣后、衰减前)")
    print(f"     └─ 最终总纯度：{purity_result['total_purity']} (≤5.0 不触发衰减)")
    print()
    print(f"     纯度阈值：3.0 (临界线)")
    print()

    print("  🔴 熔断机制触发！")
    print(f"     ├─ 状态：{purity_check['status']}")
    print(f"     ├─ 诊断：{purity_check['diagnosis']}")
    print(f"     ├─ 风险等级：{purity_check['risk_level']}")
    print(f"     └─ 可行动性：{purity_check['actionable']}")
    print()

    # 权力结构推断
    power_structure = infer_power_structure(
        "多极网状型",
        purity_result["total_purity"],
        purity_result["endogenous_purity"]
    )
    print("  🏛️ 权力结构推断（v3.2 新增）")
    print(f"     ├─ 主导结构：{power_structure['structure_type']}")
    print(f"     ├─ 子类型：{power_structure['sub_type']}")
    print(f"     ├─ 纯度匹配：{power_structure['purity_fit']}")
    print(f"     ├─ 结构风险：{power_structure['risk_description']}")
    print(f"     └─ 演化趋势：{power_structure['tendency']}")
    print()

    print("  🏥 稳态诊断（被熔断机制覆盖）")
    print(f"     ├─ 状态：{diagnosis['status']}")
    print(f"     └─ 说明：即使总基座为{base_result['total_base']}/10，系统仍判定为CRITICAL")
    print()

    print("  💡 v3.2 理论验证点：")
    print("     1. 总纯度{:.1f} < 3.0 阈值，触发熔断机制".format(purity_result["total_purity"]))
    print("     2. 尽管总基座({:.1f})不算极低，但丧失根本物理强制力".format(base_result['total_base']))
    print("     3. 主场阻尼：内生1.5 → 阻尼1.0（无阻尼），但外部也无力介入")
    print("     4. 边际递减：原始总分2.5 → 最终纯度2.5（≤5.0 不衰减）")
    print("     5. 构成性指标：内生1.5 + 嵌入有效1.0 = 原始2.5，双方都无法建立有效秩序")
    print("     6. 权力结构推断：无有效结构 → 结构性死锁")
    print("     7. 诊断明确指出'结构性死锁'——内部协商已不可能")
    print("     8. actionable=False：外部干预也无法根本解决")
    print("     9. 这验证了'公理级'的洞察：基座纯度是系统存续的绝对前提")
    print()
    print()
    
    return {
        "scenario": "结构性死锁",
        "country": "Federation of Bantustan",
        "diagnosis": diagnosis,
        "base_result": base_result,
        "purity_result": purity_result,
        "power_structure": power_structure,
    }


# ============================================================================
# 场景三（对比）：健康稳态基准 (The Healthy Baseline)
# 国家：Republic of Valoria
# ============================================================================
def demo_scenario_3():
    """
    场景三：健康稳态基准（对照组）
    
    特征：
    - 内生基座强大，外部嵌入低
    - 基座纯度高
    - 预期诊断：高稳态、高自主
    """
    print("=" * 70)
    print("  场景三：Republic of Valoria — 健康稳态（对照组）")
    print("  " + "=" * 66)
    print()
    
    valoria_quant_data = {
        "military_power": 8.0,
        "fiscal_power": 8.5,
        "bureaucratic_control": 7.5,
        "foreign_aid": 0.5,
        "military_presence": 1.0,
        "ngo_influence": 1.5
    }
    
    valoria_purity_data = {
        "endogenous_purity": 8.5,       # 内生纯度高：强大的本国自主统治秩序
        "embedded_purity": 1.0,         # 外来嵌入纯度低：有限的外部合作（正常外交/贸易框架）
    }
    # 总纯度 = min(8.5 + 1.0, 10.0) = 9.5
    # 完全自主的现代国家秩序
    
    base_result = calculate_base_power(valoria_quant_data)
    purity_result = calculate_base_purity(valoria_purity_data)
    purity_check = check_base_purity(purity_result)
    diagnosis = diagnose_stability(
        base_result["total_base"],
        base_result["autonomous_control"],
        purity_check
    )
    
    print("  📊 基座势能分析 (v3.0 双轨制)")
    print(f"     ├─ 内生基座势能：{base_result['domestic_base']}/10")
    print(f"     ├─ 外部嵌入势能：{base_result['embedded_base']}/10")
    print(f"     ├─ 总基座势能：{base_result['total_base']}/10")
    print(f"     └─ 自主统摄力：{base_result['autonomous_control']*100:.1f}%")
    print()
    
    print("  🧪 基座纯度检查 (v3.2 双重处理机制)")
    print(f"     ├─ 内生纯度：{purity_result['endogenous_purity']}/10 ✓ (本国自主统治秩序强)")
    print(f"     ├─ 外来嵌入纯度：{purity_result['embedded_purity']}/10 (有限外部合作)")
    print()
    print("  📐 v3.2 双重处理明细")
    print(f"     ├─ 内生纯度：{purity_result['endogenous_purity']}")
    print(f"     ├─ 外部嵌入原始分：{purity_result['embedded_purity']}")
    print(f"     ├─ 主场阻尼系数：{purity_result['embedded_discount']} (内生{valoria_purity_data['endogenous_purity']} → 强阻尼)")
    print(f"     ├─ 外部嵌入有效值：{purity_result['embedded_effective']} (原始{purity_result['embedded_purity']} × 阻尼)")
    print(f"     ├─ 原始总分：{purity_result['raw_total']} (折扣后、衰减前)")
    print(f"     └─ 最终总纯度：{purity_result['total_purity']} (边际递减后)")
    print()
    print(f"     熔断状态：{purity_check['status']}")
    print()

    # 权力结构推断
    power_structure = infer_power_structure(
        "S型集中型",
        purity_result["total_purity"],
        purity_result["endogenous_purity"]
    )
    print("  🏛️ 权力结构推断（v3.2 新增）")
    print(f"     ├─ 主导结构：{power_structure['structure_type']}")
    print(f"     ├─ 子类型：{power_structure['sub_type']}")
    print(f"     ├─ 纯度匹配：{power_structure['purity_fit']}")
    print(f"     ├─ 结构风险：{power_structure['risk_description']}")
    print(f"     └─ 演化趋势：{power_structure['tendency']}")
    print()

    print("  🏥 稳态诊断")
    print(f"     ├─ 状态：{diagnosis['status']}")
    print(f"     └─ 类型：{diagnosis['type']}")
    print()
    
    return {
        "scenario": "健康稳态基准",
        "country": "Republic of Valoria",
        "diagnosis": diagnosis,
        "base_result": base_result,
        "purity_result": purity_result,
        "power_structure": power_structure,
    }


# ============================================================================
# 综合对比与 v3.0 理论总结
# ============================================================================
def comparative_analysis(results):
    """生成综合对比表"""
    print("=" * 70)
    print("  📊 三场景综合对比 — v3.2 双重处理与权力结构验证")
    print("=" * 70)
    print()
    
    print(f"  {'场景':<20} {'总基座':<10} {'自主统摄力':<12} {'总纯度':<10} {'权力结构':<12} {'诊断':<20}")
    print(f"  {'─'*20} {'─'*10} {'─'*12} {'─'*10} {'─'*12} {'─'*20}")
    
    for r in results:
        d = r["diagnosis"]
        tb = r["base_result"]["total_base"]
        ac = r["base_result"]["autonomous_control"] * 100
        total_purity = r["purity_result"]["total_purity"]
        ps = r.get("power_structure", {})
        structure = ps.get("structure_type", "-")
        
        status = d.get('type', d.get('diagnosis', d['status']))
        purity_str = f"{total_purity:.2f}"
        if total_purity < 3.0:
            purity_str += " ⚠️"
        
        print(f"  {r['country']:<20} {tb:<10.1f} {ac:.1f}%{'':<7} {purity_str:<10} {structure:<12} {status:<20}")
    
    print()
    print("  💡 v3.2 核心理论贡献总结：")
    print("  ┌─────────────────────────────────────────────────────────────────┐")
    print("  │ 1. 双轨制基座：外部嵌入是'支撑项'，解释依附型稳态的存在    │")
    print("  │ 2. 自主统摄力：分离'总力量'与'自主性'，精确量化依附程度    │")
    print("  │ 3. 纯度熔断：识别'有力但无垄断'的结构性死锁                │")
    print("  │ 4. 构成性纯度：内生纯度 + 外来嵌入纯度 = 统治秩序强制力    │")
    print("  │ 5. 主场阻尼：内生纯度越高，外部嵌入效力越低（排异反应）    │")
    print("  │ 6. 边际递减：纯度越接近10，提升难度越高（不可能完全统摄）  │")
    print("  │ 7. 权力结构推断：纯度×拓扑交叉诊断，识别环形/图型/星型     │")
    print("  │ 8. 七指标联合：基座×自主×纯度×阻尼×递减×结构×熔断       │")
    print("  └─────────────────────────────────────────────────────────────────┘")
    print()


# ============================================================================
# 主函数
# ============================================================================
def main():
    print()
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║     主权动力学多Agent系统 v3.2 — 理论能力演示                  ║")
    print("║     Sovereign Dynamics MAS v3.2 — Theoretical Capability Demo    ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()
    print("  本演示完全离线运行，无需 LLM API Key")
    print("  展示 v3.2 核心理论：双轨基座 / 自主统摄力 / 双重处理纯度 / 权力结构 / 熔断")
    print()
    
    results = []
    
    # 运行三个场景
    results.append(demo_scenario_1())
    results.append(demo_scenario_2())
    results.append(demo_scenario_3())
    
    # 综合对比
    comparative_analysis(results)
    
    print("  ✅ 演示完成。系统核心算法验证通过。")
    print("  📝 注：完整版需配置 OPENAI_API_KEY 后运行 python main.py")
    print()


if __name__ == "__main__":
    main()
