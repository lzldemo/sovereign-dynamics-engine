from typing import List, Optional, Dict, Any, Annotated
from pydantic import BaseModel, Field


def merge_errors(left: List[str], right: List[str]) -> List[str]:
    return left + right


MergedErrors = Annotated[List[str], merge_errors]


class QuantInput(BaseModel):
    """量化分析输入模型。

    Attributes:
        country_name: 国家名称。
    """

    country_name: str = Field(..., description="国家名称")


class QuantOutput(BaseModel):
    """量化分析输出模型，包含所有宏观数据指标。

    Attributes:
        military_power: 军事力量评分（0-10）。
        fiscal_power: 财政力量评分（0-10）。
        bureaucratic_control: 官僚控制力评分（0-10）。
        foreign_aid: 外援规模评分（0-10）。
        military_presence: 外部军事存在评分（0-10）。
        ngo_influence: NGO 影响力评分（0-10）。
        endogenous_purity: 内生纯度评分（0-10），v3.1 新定义。
        embedded_purity: 外来嵌入纯度评分（0-10），v3.1 新定义。
        analysis_rationale: 详细的评分推理过程，逐项阐述推导逻辑。
    """

    military_power: float = Field(..., description="军事力量评分（0-10）")
    fiscal_power: float = Field(..., description="财政力量评分（0-10）")
    bureaucratic_control: float = Field(..., description="官僚控制力评分（0-10）")
    foreign_aid: float = Field(..., description="外援规模评分（0-10）")
    military_presence: float = Field(..., description="外部军事存在评分（0-10）")
    ngo_influence: float = Field(..., description="NGO 影响力评分（0-10）")
    endogenous_purity: float = Field(
        ...,
        description="内生纯度评分（0-10），衡量本国统治秩序自主产生的有效强制力",
    )
    embedded_purity: float = Field(
        ...,
        description="外来嵌入纯度评分（0-10），衡量外部势力植入的有效强制力",
    )
    analysis_rationale: str = Field(
        ...,
        description=(
            "详细的评分推理过程。请逐项阐述你是如何从已知信息或常识推断中，"
            "一步步推导出每一项物理力学评分的。必须包含："
            "1) 军事力量：依据什么事实/数据给出该分数；"
            "2) 财政力量：财政收入结构、债务水平等依据；"
            "3) 官僚控制力：政府执行力、层级效率的判断依据；"
            "4) 外援规模：援助来源、金额、依赖度分析；"
            "5) 外部军事存在：驻军规模、军事基地、联合演习等；"
            "6) NGO 影响力：境外NGO数量、活动范围、渗透深度；"
            "7) 内生纯度：本国自主统治秩序的有效强制力来源与评估依据；"
            "8) 外来嵌入纯度：外部势力植入的有效强制力来源与评估依据；"
            "这是反黑箱的关键步骤，你的推理必须透明、可追溯。"
        )
    )


class InstitutionInput(BaseModel):
    """制度分析输入模型。

    Attributes:
        country_name: 国家名称。
    """

    country_name: str = Field(..., description="国家名称")


class InstitutionOutput(BaseModel):
    """制度分析输出模型。

    Attributes:
        power_nodes: 权力节点列表。
        topology_type: 拓扑结构类型，如 "S-T混合型"。
        has_parasitic_network: 是否存在寄生网络。
        meta_consensus_strength: 元共识强度，如 "强/中/弱"。
        analysis_rationale: 详细的制度分析推理过程，逐项阐述判断依据。
    """

    power_nodes: List[str] = Field(default_factory=list, description="权力节点列表")
    topology_type: str = Field(..., description="拓扑结构类型，如 S-T混合型")
    has_parasitic_network: bool = Field(default=False, description="是否存在寄生网络")
    meta_consensus_strength: str = Field(..., description="元共识强度，如 强/中/弱")
    analysis_rationale: str = Field(
        ...,
        description=(
            "详细的制度分析推理过程。请逐项阐述你的判断依据，确保推理透明可追溯。必须包含："
            "1) 权力节点识别：你是如何识别出这些核心权力节点的，每个节点的权力来源是什么；"
            "2) 拓扑类型判定：为什么判定为该拓扑类型（如 S-T混合型）而不是其他类型"
            "（如多极网状型、寡头联盟型等），请对比说明排除其他类型的理由；"
            "3) 寄生网络检测：你依据什么迹象判断存在/不存在寄生网络，"
            "寄生网络与正式权力结构的关系是怎样的；"
            "4) 元共识强度评估：为什么判定为强/中/弱，"
            "请从意识形态、制度认同、精英共识三个维度给出具体依据。"
            "你的推理必须逻辑严谨、有据可查，避免黑箱式结论。"
        )
    )


class BasePowerResult(BaseModel):
    """基座势能计算结果模型。

    Attributes:
        domestic_base: 内生基座势能。
        embedded_base: 外部嵌入势能。
        total_base: 总基座势能。
        autonomous_control: 自主统摄力系数。
    """

    domestic_base: float = Field(..., description="内生基座势能")
    embedded_base: float = Field(..., description="外部嵌入势能")
    total_base: float = Field(..., description="总基座势能")
    autonomous_control: float = Field(..., description="自主统摄力系数")


class BasePurityResult(BaseModel):
    """基座纯度计算结果模型（v3.2 双重处理机制）。

    基座纯度 = 内生纯度 + 外来嵌入纯度（经主场阻尼折扣），经过边际递减处理。
    衡量统治秩序的有效强制力。

    Attributes:
        endogenous_purity: 内生纯度原始分。
        embedded_purity: 外来嵌入纯度原始分。
        embedded_discount: 主场阻尼系数（v3.2 新增）。
        embedded_effective: 外部嵌入有效值，折扣后（v3.2 新增）。
        raw_total: 原始总分，折扣后、衰减前（v3.2 新增）。
        total_purity: 最终总纯度，衰减后，上限 10。
    """

    endogenous_purity: float = Field(default=0.0, description="内生纯度原始分")
    embedded_purity: float = Field(default=0.0, description="外来嵌入纯度原始分")
    embedded_discount: float = Field(default=1.0, description="主场阻尼系数")
    embedded_effective: float = Field(default=0.0, description="外部嵌入有效值（折扣后）")
    raw_total: float = Field(default=0.0, description="原始总分（折扣后、衰减前）")
    total_purity: float = Field(default=0.0, description="最终总纯度（衰减后，上限10）")


class PurityCheckResult(BaseModel):
    """基座纯度检查结果模型。

    Attributes:
        status: 状态，NORMAL 或 CRITICAL。
        diagnosis: 诊断说明（CRITICAL 时存在）。
        risk_level: 风险等级（CRITICAL 时存在）。
        actionable: 是否可行动（CRITICAL 时为 False）。
    """

    status: str = Field(..., description="状态，NORMAL 或 CRITICAL")
    diagnosis: Optional[str] = Field(None, description="诊断说明")
    risk_level: Optional[str] = Field(None, description="风险等级")
    actionable: Optional[bool] = Field(None, description="是否可行动")


class PowerStructureResult(BaseModel):
    """权力结构推断结果模型（v3.2）。

    基于拓扑类型和基座纯度交叉诊断推断主导权力结构。

    Attributes:
        structure_type: 主导权力结构类型：环形/图型/星型/无有效结构。
        sub_type: 子类型，如环形下限、图型甜区、星型有限协商等。
        purity_fit: 纯度与结构的匹配度：甜区/边缘/崩溃/集中。
        risk_description: 结构风险描述。
        tendency: 结构演化趋势。
    """

    structure_type: str = Field(default="", description="主导权力结构类型")
    sub_type: str = Field(default="", description="子类型")
    purity_fit: str = Field(default="", description="纯度与结构的匹配度")
    risk_description: str = Field(default="", description="结构风险描述")
    tendency: str = Field(default="", description="结构演化趋势")


class StabilityDiagnosisResult(BaseModel):
    """稳定性诊断结果模型。

    Attributes:
        status: 稳定性状态标识。
        type: 稳定性类型描述。
    """

    status: str = Field(..., description="稳定性状态标识")
    type: Optional[str] = Field(None, description="稳定性类型描述")


class CalculationResult(BaseModel):
    """v3.2 计算结果封装模型，整合所有核心计算结果。

    Attributes:
        base_power: 基座势能计算结果（来自 calculate_base_power）。
        base_purity: 基座纯度计算结果（来自 calculate_base_purity，v3.2 双重处理）。
        purity_check: 纯度熔断检查结果（来自 check_base_purity）。
        stability: 稳定性诊断结果（来自 diagnose_stability）。
        power_structure: 权力结构推断结果（来自 infer_power_structure，v3.2 新增）。
    """

    base_power: BasePowerResult = Field(default_factory=BasePowerResult, description="基座势能计算结果")
    base_purity: BasePurityResult = Field(default_factory=BasePurityResult, description="基座纯度计算结果")
    purity_check: PurityCheckResult = Field(default_factory=PurityCheckResult, description="纯度熔断检查结果")
    stability: StabilityDiagnosisResult = Field(default_factory=StabilityDiagnosisResult, description="稳定性诊断结果")
    power_structure: PowerStructureResult = Field(default_factory=PowerStructureResult, description="权力结构推断结果")


class DiagnosisReport(BaseModel):
    """v3.2 最终诊断报告输出模型。

    Attributes:
        country_name: 国家名称。
        executive_summary: 高度概括的执行摘要，引用上游推理过程中的核心发现。
        base_power_analysis: 基座势能分析结果。
        calculation_result: 计算结果封装，包含基座纯度、稳态诊断、权力结构等。
        institution_analysis: 制度分析结果。
        stability_assessment: 稳定性评估结果。
        power_structure: 权力结构推断结果（v3.2 新增）。
        risk_warnings: 风险警告列表。
        policy_suggestions: 政策建议列表。
    """

    country_name: str = Field(..., description="国家名称")
    executive_summary: str = Field(
        ...,
        description=(
            "高度概括的执行摘要，200-400字。必须直接引用 Quant 和 Institution "
            "推理过程中的最核心发现，包括：1) 基座势能评估的关键依据；"
            "2) 权力拓扑判定的核心理由；3) 系统稳定性的总体判断；"
            "4) 最值得关注的一到两个风险点。摘要应让决策者快速掌握全局。"
        )
    )
    base_power_analysis: BasePowerResult = Field(..., description="基座势能分析结果")
    calculation_result: Optional[Any] = Field(None, description="计算结果封装，包含基座纯度等")
    institution_analysis: InstitutionOutput = Field(..., description="制度分析结果")
    stability_assessment: StabilityDiagnosisResult = Field(default_factory=StabilityDiagnosisResult, description="稳定性评估结果")
    power_structure: PowerStructureResult = Field(default_factory=PowerStructureResult, description="权力结构推断结果")
    risk_warnings: List[str] = Field(default_factory=list, description="风险警告列表")
    policy_suggestions: List[str] = Field(default_factory=list, description="政策建议列表")


class ProbeResult(BaseModel):
    """信息探针结果模型。

    轻量模型，存储信息探针 Agent 捕获的潜在社会风险信号。

    Attributes:
        risk_signals: 风险信号列表。
    """

    risk_signals: List[str] = Field(default_factory=list, description="风险信号列表")


class RedTeamResult(BaseModel):
    """红队压力测试结果模型。

    存储 RedTeam Agent 设计的极端外部冲击场景和最坏情况评估。

    Attributes:
        shock_scenarios: 冲击场景列表，每个场景包含 scenario 和 impact_assessment。
        worst_case_stability: 最坏情况下的稳定性评估。
    """

    shock_scenarios: List[Dict[str, str]] = Field(default_factory=list, description="冲击场景列表")
    worst_case_stability: str = Field("", description="最坏情况下的稳定性评估")


class AnomalyResult(BaseModel):
    """异常知识发现结果模型。

    存储 Anomaly Agent 识别出的反直觉现象和潜在新知识。

    Attributes:
        is_anomalous: 是否存在异常。
        anomaly_description: 异常现象描述。
        potential_new_insight: 潜在的新知识或洞见。
    """

    is_anomalous: bool = Field(False, description="是否存在异常")
    anomaly_description: str = Field("", description="异常现象描述")
    potential_new_insight: str = Field("", description="潜在的新知识或洞见")


class AgentState(BaseModel):
    """Agent 全局状态信封模型。

    在不同 Agent 节点间传递的全局状态，类型化地存储工作流进行中的所有数据。

    Attributes:
        country_name: 国家名称。
        quant_output: 量化分析输出结果（可选）。
        institution_output: 制度分析输出结果（可选）。
        calculation_result: 计算结果封装（可选）。
        final_report: 最终诊断报告（可选）。
        errors: 错误信息列表，默认为空列表。
    """

    country_name: str = Field(..., description="国家名称")
    quant_output: Optional[QuantOutput] = Field(None, description="量化分析输出结果")
    institution_output: Optional[InstitutionOutput] = Field(None, description="制度分析输出结果")
    probe_result: Optional[ProbeResult] = Field(None, description="信息探针结果")
    calculation_result: Optional[CalculationResult] = Field(None, description="计算结果封装")
    redteam_result: Optional[RedTeamResult] = Field(None, description="红队压力测试结果")
    anomaly_result: Optional[AnomalyResult] = Field(None, description="异常知识发现结果")
    final_report: Optional[DiagnosisReport] = Field(None, description="最终诊断报告")
    errors: MergedErrors = Field(default_factory=list, description="错误信息列表")
