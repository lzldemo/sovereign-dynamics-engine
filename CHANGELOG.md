# Changelog

All notable changes to this project will be documented in this file.

## [v3.2] - 2026-06-30

### 双重处理纯度机制与权力结构推断

#### 核心算法
- **新增 `calculate_embedded_discount` 函数**：主场阻尼系数计算
  - 内生纯度越高 → 外部嵌入效力越低（排异反应）
  - 分段线性函数：内生 ≤ 3.0 阻尼 1.0，内生 > 9.0 阻尼趋近 0

- **新增 `apply_diminishing_return` 函数**：边际递减处理
  - 纯度越接近 10 → 提升难度越高（不可能完全统摄公理）
  - 对数压缩：原始总分 ≤ 5.0 不衰减，> 5.0 开始压缩
  - 理论上限约 9.17

- **重构 `calculate_base_purity` 函数**：v3.2 双重处理机制
  - 第一层：主场阻尼折扣外部嵌入效力
  - 第二层：边际递减压缩原始总分
  - 返回值新增：`embedded_discount`, `embedded_effective`, `raw_total`

- **新增 `infer_power_structure` 函数**：权力结构推断
  - 基于基座纯度 × 制度拓扑的交叉诊断
  - 三种结构：环形 (3.0-8.5)、图型 (5.0-7.5)、星型 (7.0-9.5)
  - 子类型细分：环形下限/上限、图型甜区/边缘、星型集中/有限协商

- **新增 `full_diagnosis` 函数**：一站式综合诊断
  - 整合基座势能、双重处理纯度、熔断检查、稳态诊断、权力结构推断

- **更新 `check_base_purity` 和 `diagnose_stability`**：docstring 标注 v3.2

#### 数据模型
- **更新 `BasePurityResult` 模型**：新增 3 字段
  - `embedded_discount` - 主场阻尼系数
  - `embedded_effective` - 外部嵌入有效值（折扣后）
  - `raw_total` - 原始总分（折扣后、衰减前）

- **新增 `PowerStructureResult` 模型**：权力结构推断结果
  - `structure_type` - 主导权力结构类型
  - `sub_type` - 子类型
  - `purity_fit` - 纯度与结构的匹配度
  - `risk_description` - 结构风险描述
  - `tendency` - 结构演化趋势

- **更新 `CalculationResult` 模型**：
  - `stability_diagnosis` → `stability`（类型化为 StabilityDiagnosisResult）
  - 新增 `power_structure` 字段

- **更新 `DiagnosisReport` 模型**：
  - 新增 `power_structure` 字段
  - `stability_assessment` 类型化为 StabilityDiagnosisResult

#### 工作流更新
- **重构 `calculate_node` 函数**：
  - 从分步调用 5 个函数改为调用 `full_diagnosis()` 一站式诊断
  - 导入精简：只导入 `full_diagnosis` 一个函数

#### Markdown 渲染器
- **新增 §2.4 双重处理明细表**：原始输入/主场阻尼/边际递减三层处理展示
- **新增 §四-二 权力结构推断章节**：结构区间参照表 + 五维度评估
- **更新版本号**：v3.1 → v3.2

#### 演示脚本
- **三场景完整展示 v3.2 双重处理明细**：
  - Aridia：内生 2.0 → 阻尼 1.0，外部有效 7.0，原始 9.0，最终 8.66
  - Bantustan：内生 1.5 → 阻尼 1.0，外部有效 1.0，原始 2.5，最终 2.5（熔断）
  - Valoria：内生 8.5 → 阻尼 0.1833，外部有效 0.18，原始 8.68，最终 8.48

- **三场景新增权力结构推断输出**：
  - Aridia → 星型高度集中
  - Bantustan → 无有效结构：结构性死锁
  - Valoria → 星型有限协商

#### 测试更新
- **新增 `test_power_structure_inference` 测试**：4 个场景验证权力结构推断
- **更新断言**：新增 `embedded_discount`、`embedded_effective`、`raw_total`、`power_structure` 断言
- **测试数量**：7 项 → **8 项**

#### Streamlit 界面
- **修复 AttributeError**：`stability_assessment` Pydantic 对象访问方式
  - `sa.get('status')` → `getattr(sa, 'status', 'N/A')`

#### 其他
- **新增国家数据模块**：`src/data/countries.py`，125 个国家按地区分类
- **新增 Streamlit 启动脚本**：`run_app.bat` (Windows)

---

## [v3.1] - 2026-06-29

### 基座纯度理论重构

#### 核心算法
- **重构 `calculate_base_purity` 函数**：从三项加权平均改为构成性指标
  - 新公式：基座纯度 = 内生纯度 + 外来嵌入纯度，上限 10 分
  - 返回 `{endogenous_purity, embedded_purity, total_purity}` 字典
  - 衡量统治秩序的有效强制力，两者此消彼长

- **更新 `check_base_purity` 函数**：
  - 参数从 `purity_score: float` 改为 `purity_result: dict`
  - 从 `total_purity` 字段读取总纯度进行阈值判断
  - 诊断信息更新为更精确的描述："丧失维持超越部落级别秩序的物理强制力"

- **更新 `diagnose_stability` 函数**：
  - 中等稳态 status 从 `MEDIUM_STABILITY` 改为 `MODERATE`
  - 低稳态 status 从 `LOW_STABILITY` 改为 `CRITICAL`
  - docstring 更新为 v3.1 版本

#### 数据模型
- **新增 `BasePurityResult` 模型**：封装纯度构成三要素
  - `endogenous_purity` - 内生纯度
  - `embedded_purity` - 外来嵌入纯度
  - `total_purity` - 总纯度（上限 10）

- **更新 `QuantOutput` 模型**：
  - 移除 `coercive_monopoly`, `fiscal_autonomy`, `personnel_control` 字段
  - 新增 `endogenous_purity` 字段：内生纯度评分
  - 新增 `embedded_purity` 字段：外来嵌入纯度评分
  - 更新 `analysis_rationale` 描述，新增两项评分的推理要求

- **更新 `CalculationResult` 模型**：
  - `base_purity` 字段类型从 `float` 改为 `BasePurityResult`

#### 测试更新
- 更新 `NORMAL_QUANT_DATA`：使用 `endogenous_purity: 6.0`, `embedded_purity: 2.5`
- 更新 `LOW_PURITY_QUANT_DATA`：使用 `endogenous_purity: 1.5`, `embedded_purity: 1.0`
- 更新所有相关断言以适配新的 `BasePurityResult` 结构

#### 演示脚本更新
- **场景一 (Republic of Aridia)**：
  - 内生纯度 2.0 + 嵌入纯度 7.0 = 总纯度 9.0
  - 高稳态低自主，外部力量有效维持秩序

- **场景二 (Federation of Bantustan)**：
  - 内生纯度 1.5 + 嵌入纯度 1.0 = 总纯度 2.5
  - 触发熔断，结构性死锁

- **场景三 (Republic of Valoria)**：
  - 内生纯度 8.5 + 嵌入纯度 1.0 = 总纯度 9.5
  - 高稳态高自主，完全自主的现代国家秩序

---

## [v3.0] - 2026-06-29

### 系统基础架构

#### 核心算法
- 实现 `calculate_base_power`：双轨基座势能计算
  - 内生基座 = 军事×0.4 + 财政×0.4 + 官僚控制×0.2
  - 外部嵌入基座 = 外援×0.3 + 军事存在×0.4 + NGO影响×0.3
  - 自主统摄力系数 = 内生基座 / 总基座

- 实现 `check_base_purity`：纯度熔断机制
  - 纯度 < 3.0 → CRITICAL 状态
  - 触发后覆盖所有稳定性诊断

- 实现 `diagnose_stability`：稳定性诊断矩阵
  - 高稳态/中等稳态/低稳态三级分层
  - 结合自主统摄力系数细分类型

#### 多 Agent 系统
- **Quant Agent**：宏观数据审计员，Instructor 结构化输出
- **Institution Agent**：制度拓扑分析师，Instructor 结构化输出
- **Probe Agent**：信息探针，LangChain 自由文本输出
- **RedTeam Agent**：红队压力测试，LangChain 自由文本输出
- **Anomaly Agent**：异常知识发现，LangChain 自由文本输出
- **Chief Agent**：主控架构师，LangChain 自由文本输出

#### 工作流编排
- 使用 LangGraph StateGraph 构建状态机
- 并行入口：quant_node + institution_node
- 分级汇聚：最终汇入 chief_node
- 全局状态：AgentState Pydantic 模型

#### 基础设施
- 双 LLM 工厂模式：
  - `create_llm()` - LangChain ChatOpenAI，自由文本输出
  - `create_instructor_client()` - Instructor AsyncInstructor，Pydantic 结构化输出
- DeepSeek API 兼容（OpenAI SDK）
- Pydantic-settings 配置管理
- 审计推理过程（analysis_rationale）：Quant 和 Institution 强制透明推理
- Chief Agent 审计上游推理过程并生成 executive_summary

#### 测试
- 7 项测试覆盖：
  - calculate_node 正常/缺失/熔断场景
  - 完整工作流：成功执行/全段填充/熔断场景/Chief 失败容错