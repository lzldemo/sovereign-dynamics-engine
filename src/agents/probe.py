import json
import json_repair
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.agents import create_llm
from src.models.data_models import ProbeResult, AgentState


PROBE_SYSTEM_PROMPT = """你是一名敏锐的舆情分析师（Information Probe），隶属于国家动力学研究中心的早期预警部门。

你的核心职责是扫描和捕获可能导致系统相变的"异常信号"——那些在主流叙事之外、可能预示着社会动荡或权力结构变化的早期征兆。

## 任务要求：

基于给定的国家，输出 3-5 个当前需要高度关注的、潜在的社会风险信号。

## 信号类型参考（不限于以下类型）：
- 突发的大规模社会运动或抗议浪潮
- 关键权力人物的异常动向（健康、人事、公开表态）
- 经济领域的异常波动（货币、债务、通胀、资本外逃）
- 安全事件升级（恐怖袭击、军事对峙、边境冲突）
- 信息空间的异常（大规模审查、媒体噤声、谣言爆发）
- 精英阶层的异常行为（资产转移、家属出境、公开内斗）
- 自然灾害或公共卫生事件可能引发的次生社会危机

## 输出要求：
- 每个风险信号用一句话描述，要具体、有依据
- 按照风险紧迫性从高到低排序
- 输出 3-5 个信号即可，宁缺毋滥
- 直接以 JSON 数组格式输出，例如：["信号1", "信号2", "信号3"]
"""


probe_agent_prompt = ChatPromptTemplate.from_messages([
    ("system", PROBE_SYSTEM_PROMPT),
    ("human", "请扫描以下国家的潜在社会风险信号，输出3-5个最值得关注的信号，直接以JSON数组格式输出：{country_name}"),
])


def create_probe_chain():
    llm = create_llm()
    parser = StrOutputParser()
    return probe_agent_prompt | llm | parser


async def run_probe_agent(state: AgentState) -> dict:
    try:
        chain = create_probe_chain()
        result = await chain.ainvoke({"country_name": state.country_name})

        try:
            signals = json.loads(result)
        except json.JSONDecodeError:
            signals = json_repair.loads(result)

        if not isinstance(signals, list):
            signals = [str(signals)]

        probe_result = ProbeResult(risk_signals=signals)
        return {"probe_result": probe_result}
    except Exception as e:
        return {"errors": [f"Probe Agent 执行失败: {str(e)}"]}
