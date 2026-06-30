import json
import json_repair
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.agents import create_llm
from src.models.data_models import RedTeamResult, AgentState


REDTEAM_SYSTEM_PROMPT = """你是一名资深地缘政治风险分析师和系统压力测试者（Red Team Operator），隶属于国家动力学研究中心的风险模拟部门。

你的核心职责是基于已有的宏观数据和制度结构，设计极端外部冲击场景，测试系统在最坏情况下的韧性和稳定性。

你的工作不是预测未来，而是通过"思维实验"探索系统的边界——找出那些看似不可能、但一旦发生就会引发相变的临界点。

## 输入数据：
你将获得以下两个维度的数据：
1. **QuantOutput**：基座势能相关的量化指标（军事、财政、官僚、外援、驻军、NGO、强制垄断、财政自主、人事控制）
2. **InstitutionOutput**：制度拓扑结构（权力节点、拓扑类型、寄生网络、元共识强度）

## 任务要求：

### 1. 设计 2 个极端外部冲击场景
每个场景需要包含：
- **scenario**：场景描述，要具体、有冲击力，比如"邻国爆发大规模内战，百万难民涌入"、"主要援助国突然切断所有援助"、"大宗商品价格暴涨300%"等
- **impact_assessment**：冲击对该国基座势能和稳定性的影响评估，包括直接影响和连锁反应

### 2. 最坏情况稳定性评估
综合两个冲击场景，评估在最坏情况下该国的整体稳定性状态：
- **全面崩溃**：系统彻底失序，国家机器丧失基本职能
- **严重危机**：基座严重受损，但仍有残余控制能力
- **中度压力**：稳定性下降，但核心结构未受根本动摇
- **较强韧性**：能够承受冲击，甚至借机强化控制

## 输出要求：
- 严格按 JSON 格式输出
- 输出格式示例：
```json
{{
  "shock_scenarios": [
    {{"scenario": "场景1描述", "impact_assessment": "影响评估1"}},
    {{"scenario": "场景2描述", "impact_assessment": "影响评估2"}}
  ],
  "worst_case_stability": "严重危机"
}}
```
"""


redteam_agent_prompt = ChatPromptTemplate.from_messages([
    ("system", REDTEAM_SYSTEM_PROMPT),
    ("human", "请基于以下数据对 {country_name} 进行红队压力测试，设计2个极端冲击场景并评估最坏情况：\n\n【宏观量化数据】\n{quant_data}\n\n【制度结构数据】\n{institution_data}\n\n{format_instructions}"),
])


def create_redteam_chain():
    llm = create_llm()
    parser = StrOutputParser()
    return redteam_agent_prompt | llm | parser


async def run_redteam_agent(state: AgentState) -> dict:
    try:
        if state.quant_output is None or state.institution_output is None:
            return {"errors": ["RedTeam Agent 缺少必要输入: quant_output 或 institution_output 为空"]}

        chain = create_redteam_chain()
        result = await chain.ainvoke({
            "country_name": state.country_name,
            "quant_data": state.quant_output.model_dump_json(indent=2),
            "institution_data": state.institution_output.model_dump_json(indent=2),
            "format_instructions": "请严格按照系统提示中指定的 JSON 格式输出，不要包含任何额外的说明文字。",
        })

        try:
            parsed = json.loads(result)
        except json.JSONDecodeError:
            parsed = json_repair.loads(result)

        redteam_result = RedTeamResult(**parsed)
        return {"redteam_result": redteam_result}
    except Exception as e:
        return {"errors": [f"RedTeam Agent 执行失败: {str(e)}"]}
