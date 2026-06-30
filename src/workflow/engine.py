from langgraph.graph import StateGraph, START, END
from src.models.data_models import (
    AgentState,
    CalculationResult,
    BasePowerResult,
    BasePurityResult,
    PurityCheckResult,
    StabilityDiagnosisResult,
    PowerStructureResult,
)
from src.agents.quant import run_quant_agent
from src.agents.institution import run_institution_agent
from src.agents.probe import run_probe_agent
from src.agents.redteam import run_redteam_agent
from src.agents.anomaly import run_anomaly_agent
from src.agents.chief import run_chief_agent
from src.algorithms.v3_calculator import full_diagnosis


def calculate_node(state: AgentState) -> dict:
    """
    v3.2 计算节点：基座势能 + 双重处理纯度 + 权力结构推断
    """
    quant_output = state.quant_output
    institution_output = state.institution_output

    if quant_output is None:
        return {"errors": ["Quant 数据缺失，无法执行计算"]}

    # 获取拓扑类型
    topology_type = "未知"
    if institution_output is not None:
        topology_type = institution_output.topology_type

    # 调用 v3.2 一站式诊断
    quant_data = quant_output.model_dump()
    diagnosis = full_diagnosis(quant_data, topology_type)

    # 封装结果
    calculation_result = CalculationResult(
        base_power=BasePowerResult(**diagnosis["base_power"]),
        base_purity=BasePurityResult(**diagnosis["base_purity"]),
        purity_check=PurityCheckResult(**diagnosis["purity_check"]),
        stability=StabilityDiagnosisResult(**diagnosis["stability"]),
        power_structure=PowerStructureResult(**diagnosis["power_structure"]),
    )

    return {"calculation_result": calculation_result}


def create_sovereign_dynamics_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("quant_node", run_quant_agent)
    workflow.add_node("institution_node", run_institution_agent)
    workflow.add_node("probe_node", run_probe_agent)
    workflow.add_node("calculate_node", calculate_node)
    workflow.add_node("redteam_node", run_redteam_agent)
    workflow.add_node("anomaly_node", run_anomaly_agent)
    workflow.add_node("chief_node", run_chief_agent)

    workflow.add_edge(START, "quant_node")
    workflow.add_edge(START, "institution_node")

    workflow.add_edge("quant_node", "probe_node")
    workflow.add_edge("quant_node", "calculate_node")

    workflow.add_edge("quant_node", "redteam_node")
    workflow.add_edge("institution_node", "redteam_node")

    workflow.add_edge("calculate_node", "anomaly_node")

    workflow.add_edge("probe_node", "chief_node")
    workflow.add_edge("redteam_node", "chief_node")
    workflow.add_edge("calculate_node", "chief_node")
    workflow.add_edge("anomaly_node", "chief_node")

    workflow.add_edge("chief_node", END)

    return workflow.compile()
