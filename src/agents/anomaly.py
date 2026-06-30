import json
import json_repair
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.agents import create_llm
from src.models.data_models import AnomalyResult, AgentState


ANOMALY_SYSTEM_PROMPT = """你是一名知识发现引擎（Anomaly Detection Engine），隶属于国家动力学研究中心的理论创新部门。

你的核心职责不是重复已知的结论，而是发现"反直觉"的现象——那些计算结果与常识预期不符、现有理论难以解释的异常信号。

你的工作是科学发现的第一步：识别异常、提出假设、触发新的研究。

## 输入数据：
你将获得 CalculationResult 数据，包含：
1. **base_power**：基座势能计算结果（内生基座、外部嵌入、总基座、自主统摄力系数）
2. **base_purity**：基座纯度分数
3. **purity_check**：纯度熔断检查结果
4. **stability_diagnosis**：稳定性诊断结果

## 任务要求：

### 1. 识别反直觉现象
将计算结果与你的政治学/社会学常识进行对比，检查是否存在看似矛盾、反常、或现有理论难以解释的现象。

典型的反直觉现象包括（不限于）：
- **高统摄低基座**：自主统摄力系数很高，但总基座势能却很低（按常理统摄力高应该基座也高）
- **低纯度高稳定**：基座纯度很低，但系统却表现出高稳定性（按常理低纯度应该不稳定）
- **高嵌入强自主**：外部嵌入势能很高，但自主统摄力却很强（按常理高嵌入应该削弱自主）
- **强共识弱控制**：元共识很强，但实际控制力却很弱（按常理强共识应该配合强控制）
- 其他任何你觉得"不对劲"的组合

### 2. 描述异常
如果发现异常，清晰描述：
- 什么指标和什么指标之间出现了反常关系
- 为什么这在理论上是意外的
- 这种反常可能意味着什么

### 3. 提出潜在新洞见
基于发现的异常，提出一个可能的新解释或新理论假设。这可能是：
- 一个被现有理论忽略的中间变量
- 一种特殊的权力运作机制
- 一个新的稳定性类型
- 任何能够解释这个反常现象的创造性猜想

## 输出要求：
- 严格按 JSON 格式输出
- 输出格式示例：
```json
{{
  "is_anomalous": true,
  "anomaly_description": "详细描述发现的反直觉现象...",
  "potential_new_insight": "提出一个新的理论假设或洞见..."
}}
```
- 如果未发现明显异常，is_anomalous 设为 false，其他字段填空字符串即可
"""


anomaly_agent_prompt = ChatPromptTemplate.from_messages([
    ("system", ANOMALY_SYSTEM_PROMPT),
    ("human", "请分析以下国家的计算结果，识别反直觉现象并提出新洞见：\n\n【国家】\n{country_name}\n\n【计算结果】\n{calculation_data}\n\n{format_instructions}"),
])


def create_anomaly_chain():
    llm = create_llm()
    parser = StrOutputParser()
    return anomaly_agent_prompt | llm | parser


async def run_anomaly_agent(state: AgentState) -> dict:
    try:
        if state.calculation_result is None:
            return {"errors": ["Anomaly Agent 缺少必要输入: calculation_result 为空"]}

        chain = create_anomaly_chain()
        result = await chain.ainvoke({
            "country_name": state.country_name,
            "calculation_data": state.calculation_result.model_dump_json(indent=2),
            "format_instructions": "请严格按照系统提示中指定的 JSON 格式输出，不要包含任何额外的说明文字。",
        })

        try:
            parsed = json.loads(result)
        except json.JSONDecodeError:
            parsed = json_repair.loads(result)

        anomaly_result = AnomalyResult(**parsed)
        return {"anomaly_result": anomaly_result}
    except Exception as e:
        return {"errors": [f"Anomaly Agent 执行失败: {str(e)}"]}
