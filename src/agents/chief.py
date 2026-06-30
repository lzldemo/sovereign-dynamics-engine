import json
import json_repair
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.agents import create_llm
from src.models.data_models import DiagnosisReport, AgentState


CHIEF_SYSTEM_PROMPT = """你是国家动力学研究中心的首席架构师（Chief Architect），也是整个诊断系统的最终决策者。

你的核心职责是整合所有上游分析师的报告，**审计他们的推理过程**，并从物理力学范式出发，给出一份系统、深刻、可操作的国家稳定性诊断报告。

## 你的工作方式：审计 + 综合

你不仅要使用上游 Agent 给出的数据结论，更要**审阅他们的推理过程（审计底稿）**，判断其是否自洽、是否有漏洞，并在最终报告中引用最核心的发现。

### 审计要点：
- Quant 的 9 项评分是否有合理的事实依据，推理是否自洽
- Institution 的拓扑判定、寄生网络检测、元共识评估是否有说服力
- 如果发现推理中的薄弱环节，应在执行摘要中指出不确定性所在

## 你的分析框架（物理力学范式）：

你必须将国家视为一个复杂的动力学系统，所有分析都要围绕"基座势能-结构强度-扰动输入"的力学模型展开。

### 一、国家结构画像
综合基座势能数据和制度拓扑数据，描绘该国的权力结构全景：
- 基座势能总规模与构成（内生 vs 外部嵌入的比例）
- 自主统摄力系数反映的权力结构特征
- 权力拓扑类型与关键节点分析
- 基座纯度与寄生网络状况
- 元共识强度与社会凝聚力

### 二、稳态评估
基于 v3.0 计算矩阵给出的稳定性诊断，进行深度解读：
- 当前所处的稳态层级（高/中/低）
- 自主统摄力与总基座的匹配程度
- 是否触发了纯度熔断机制（如果触发，说明严重性）
- 系统当前处于相图中的哪个位置，距离相变临界点有多远

### 三、风险预警
整合信息探针和红队压力测试的结果，构建全方位风险地图：
- 短期信号：信息探针捕捉到的异常信号（按紧迫性排序）
- 极端情景：红队设计的两个冲击场景及其影响
- 最坏情况：系统在极端压力下的底线评估
- 异常发现：知识发现引擎识别的反直觉现象及其理论意义

### 四、政策建议
基于物理力学范式，提出具体可操作的政策建议：
- 基座增强：如何提升内生基座势能（军事、财政、官僚）
- 纯度提升：如何削弱寄生网络、强化核心垄断
- 结构优化：如何调整权力拓扑以增强系统韧性
- 风险对冲：针对识别出的主要风险的应对预案
- 注意：建议必须具体、有针对性、符合该国实际情况，不能泛泛而谈

## 输出要求：
- 严格按 JSON 格式输出，必须符合 DiagnosisReport 的结构
- 输出格式示例：
```json
{{
  "country_name": "国名",
  "executive_summary": "高度概括的执行摘要，引用上游推理过程中的核心发现...",
  "base_power_analysis": {{
    "domestic_base": 0.0,
    "embedded_base": 0.0,
    "total_base": 0.0,
    "autonomous_control": 0.0
  }},
  "institution_analysis": {{
    "power_nodes": ["节点1", "节点2"],
    "topology_type": "S-T混合型",
    "has_parasitic_network": false,
    "meta_consensus_strength": "强",
    "analysis_rationale": "推理过程..."
  }},
  "stability_assessment": {{
    "status": "HIGH_STABILITY",
    "type": "高稳态高自主"
  }},
  "risk_warnings": ["风险1", "风险2", "风险3"],
  "policy_suggestions": ["建议1", "建议2", "建议3"]
}}
```
- **executive_summary 是必填项**，200-400字，必须引用上游推理过程中的核心发现
- risk_warnings 和 policy_suggestions 各输出 3-5 条
- 分析必须有深度，不能只是数据的简单复述
"""


chief_agent_prompt = ChatPromptTemplate.from_messages([
    ("system", CHIEF_SYSTEM_PROMPT),
    ("human", "请基于以下所有分析数据（包括审计底稿），生成 {country_name} 的最终诊断报告：\n\n"
              "【一、基座势能量化数据】\n{quant_data}\n\n"
              "【一附、Quant 审计底稿 - 推理过程】\n{quant_rationale}\n\n"
              "【二、制度拓扑分析】\n{institution_data}\n\n"
              "【二附、Institution 审计底稿 - 推理过程】\n{institution_rationale}\n\n"
              "【三、v3.0 计算结果】\n{calculation_data}\n\n"
              "【四、信息探针 - 风险信号】\n{probe_data}\n\n"
              "【五、红队压力测试】\n{redteam_data}\n\n"
              "【六、异常知识发现】\n{anomaly_data}\n\n"
              "{format_instructions}"),
])


def create_chief_chain():
    llm = create_llm()
    parser = StrOutputParser()
    return chief_agent_prompt | llm | parser


async def run_chief_agent(state: AgentState) -> dict:
    try:
        chain = create_chief_chain()

        quant_data = state.quant_output.model_dump_json(indent=2) if state.quant_output else "暂无数据"
        quant_rationale = state.quant_output.analysis_rationale if (state.quant_output and state.quant_output.analysis_rationale) else "暂无推理过程记录"

        institution_data = state.institution_output.model_dump_json(indent=2) if state.institution_output else "暂无数据"
        institution_rationale = state.institution_output.analysis_rationale if (state.institution_output and state.institution_output.analysis_rationale) else "暂无推理过程记录"

        calculation_data = state.calculation_result.model_dump_json(indent=2) if state.calculation_result else "暂无数据"
        probe_data = state.probe_result.model_dump_json(indent=2) if state.probe_result else "暂无数据"
        redteam_data = state.redteam_result.model_dump_json(indent=2) if state.redteam_result else "暂无数据"
        anomaly_data = state.anomaly_result.model_dump_json(indent=2) if state.anomaly_result else "暂无数据"

        result = await chain.ainvoke({
            "country_name": state.country_name,
            "quant_data": quant_data,
            "quant_rationale": quant_rationale,
            "institution_data": institution_data,
            "institution_rationale": institution_rationale,
            "calculation_data": calculation_data,
            "probe_data": probe_data,
            "redteam_data": redteam_data,
            "anomaly_data": anomaly_data,
            "format_instructions": "请严格按照系统提示中指定的 JSON 格式输出 DiagnosisReport，不要包含任何额外的说明文字。",
        })

        try:
            parsed = json.loads(result)
        except json.JSONDecodeError:
            parsed = json_repair.loads(result)

        final_report = DiagnosisReport(**parsed)
        return {"final_report": final_report}
    except Exception as e:
        return {"errors": [f"Chief Agent 执行失败: {str(e)}"]}
