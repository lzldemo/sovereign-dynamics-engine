# 主权动力学多 Agent 系统 (Sovereign Dynamics MAS)

基于物理力学范式的国家稳定性智能诊断系统，采用多 Agent 协作架构，从基座势能、制度拓扑、信息探针、红队压力测试等多个维度对国家动力学系统进行定量分析与稳定性评估。

## 理论来源
[Sovereign Dynamics: The Topology of State Power](https://sovereigndynamics.substack.com/p/sovereignty-dynamics-a-framework)

[Endogenous Logic: The Evolutionary Dynamics of Star, Mesh, and Ring](https://sovereigndynamics.substack.com/p/endogenous-logic-the-evolutionary)

## 版本

当前版本：**v3.2**

核心理论：**双轨基座 + 双重处理纯度 + 权力结构推断 + 熔断机制**

## 项目架构

```
sovereign-dynamics-engine/
├── src/
│   ├── agents/              # Agent 模块
│   │   ├── __init__.py      # LLM 工厂方法
│   │   ├── quant.py         # 宏观数据审计员 (Quant)
│   │   ├── institution.py   # 制度拓扑分析师 (Institution)
│   │   ├── probe.py         # 信息探针 (Probe)
│   │   ├── redteam.py       # 红队压力测试 (RedTeam)
│   │   ├── anomaly.py       # 异常知识发现 (Anomaly)
│   │   └── chief.py         # 主控架构师 (Chief)
│   ├── algorithms/          # 核心算法
│   │   └── v3_calculator.py # v3.2 双轨基座、双重处理纯度、权力结构推断
│   ├── models/              # 数据模型
│   │   └── data_models.py   # Pydantic 数据模型定义
│   ├── workflow/            # 工作流编排
│   │   └── engine.py        # LangGraph 工作流引擎
│   ├── renderers/           # 渲染器模块
│   │   └── markdown_renderer.py # Markdown 报告渲染
│   ├── data/                # 数据模块
│   │   └── countries.py     # 125 个国家列表
│   └── config.py            # 配置管理
├── tests/
│   └── test_workflow.py     # 工作流测试 (8 项测试)
├── reports/                 # 生成的 Markdown 报告目录
├── main.py                  # 系统入口 (CLI)
├── app.py                   # Streamlit 可视化界面
├── run_app.bat              # Streamlit 启动脚本
├── demo_v3_capabilities.py  # v3.2 理论能力演示（离线）
├── requirements.txt         # 依赖列表
└── .env                     # 环境变量
```

## 核心理论 (v3.2)

### 1. 双轨基座势能 (v3.0)
- **内生基座势能**：军事×0.4 + 财政×0.4 + 官僚控制×0.2
- **外部嵌入势能**：外援×0.3 + 军事存在×0.4 + NGO影响×0.3
- **总基座势能** = 内生基座 + 外部嵌入
- **自主统摄力系数** = 内生基座 / 总基座

### 2. 双重处理纯度机制 (v3.2)
基座纯度经过两层处理，更精确地量化统治秩序的有效强制力：

**第一层：主场阻尼**
- 内生纯度越高 → 外部嵌入效力越低（排异反应）
- 分段函数：
  - 内生 ≤ 3.0：阻尼系数 1.0（无阻尼）
  - 内生 3.0-6.0：阻尼系数从 1.0 降至 0.6
  - 内生 6.0-9.0：阻尼系数从 0.6 降至 0.1
  - 内生 > 9.0：阻尼系数趋近 0（几乎完全排斥）

**第二层：边际递减**
- 纯度越接近 10 → 提升难度越高（不可能完全统摄公理）
- 对数压缩：原始总分 ≤ 5.0 不衰减，> 5.0 开始压缩
- 理论上限约 9.17

### 3. 权力结构推断 (v3.2)
基于基座纯度 × 制度拓扑的交叉诊断：

| 结构类型 | 纯度区间 | 决策特征 |
|----------|---------|----------|
| ⭐ 星型 | 7.0 - 9.5 | 集中决策，纯度越高越排斥博弈 |
| 🟡 图型 | 5.0 - 7.5 | 博弈决策，需纯度担保但不能太高 |
| 🔵 环形 | 3.0 - 8.5 | 共识驱动，下限崩溃，上限分权 |

### 4. 纯度熔断机制
- 当总纯度 < 3.0 时，系统触发结构性死锁熔断
- 此时所有稳定性诊断均失效，直接返回 CRITICAL 状态
- 权力结构推断为"无有效结构：结构性死锁"

### 5. 稳定性诊断矩阵
| 总基座 | 高自主 | 中自主 | 低自主 |
|--------|--------|--------|--------|
| ≥ 7.0 | 高稳态高自主 | 高稳态中自主 | 高稳态低自主 |
| ≥ 5.0 | 中等稳态高自主 | - | 中等稳态低自主 |
| < 5.0 | - | 低稳态/危机 | - |

## 快速开始

### 环境要求
- Python 3.11+
- DeepSeek API Key（或兼容 OpenAI SDK 的 API）

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置 API Key

编辑 `.env` 文件：

```env
OPENAI_API_KEY=your-deepseek-api-key
```

### 运行离线演示

无需 API Key，直接运行演示脚本验证核心算法：

```bash
python demo_v3_capabilities.py
```

### 运行完整系统

```bash
# CLI 方式
python main.py

# Streamlit 可视化界面
streamlit run app.py
# 或双击 run_app.bat (Windows)
```

### 运行测试

```bash
python -m pytest tests/test_workflow.py -v
```

## Agent 角色说明

| Agent | 角色 | 输出 | 实现方式 |
|-------|------|------|----------|
| **Quant** | 宏观数据审计员 | 基座势能各项评分 + 纯度评分 | Instructor (Pydantic结构化输出) |
| **Institution** | 制度拓扑分析师 | 权力节点、拓扑类型、寄生网络、元共识 | Instructor (Pydantic结构化输出) |
| **Probe** | 信息探针 | 潜在社会风险信号 | LangChain Chain (自由文本) |
| **RedTeam** | 红队压力测试 | 冲击场景 + 最坏情况评估 | LangChain Chain (自由文本) |
| **Anomaly** | 异常知识发现 | 反直觉现象 + 新洞见 | LangChain Chain (自由文本) |
| **Chief** | 主控架构师 | 最终诊断报告 | LangChain Chain (自由文本) |

## 工作流结构

```
         ┌──────────┐    ┌───────────────┐
         │   START  │───▶│  quant_node   │
         └──────────┘    └───────────────┘
              │                  │  │  │  │
              │                  │  │  │  └───────┐
              │                  │  │  └─────┐    │
              │                  │  └───┐    │    │
              ▼                  ▼      ▼    ▼    ▼
         ┌───────────────┐  ┌───────┐ ┌─────┐ ┌───────┐
         │institution_node│  │probe_ │ │calc │ │redteam│
         └───────────────┘  │ node  │ │node│ │ _node │
              │             └───────┘ └─────┘ └───────┘
              │                 │        │       │
              │                 │        │       │
              └─────────────────┴────────┴───────┘
                                       │
                                       ▼
                                ┌─────────────┐
                                │ anomaly_node│
                                └─────────────┘
                                       │
                                       ▼
                                ┌─────────────┐
                                │ chief_node  │
                                └─────────────┘
                                       │
                                       ▼
                                  ┌─────────┐
                                  │   END   │
                                  └─────────┘
```

## 核心文件说明

### [src/algorithms/v3_calculator.py](src/algorithms/v3_calculator.py)
v3.2 核心算法实现：
- `calculate_embedded_discount()` - 主场阻尼系数计算
- `apply_diminishing_return()` - 边际递减函数
- `calculate_base_power()` - 双轨基座势能计算
- `calculate_base_purity()` - 双重处理纯度计算
- `check_base_purity()` - 纯度熔断检查
- `diagnose_stability()` - 稳定性诊断矩阵
- `infer_power_structure()` - 权力结构推断
- `full_diagnosis()` - 一站式综合诊断

### [src/models/data_models.py](src/models/data_models.py)
全部 Pydantic 数据模型定义，包括：
- QuantOutput / InstitutionOutput
- BasePowerResult / BasePurityResult (v3.2: 新增 3 字段)
- PowerStructureResult (v3.2 新增)
- CalculationResult / DiagnosisReport
- AgentState (全局状态)

### [src/workflow/engine.py](src/workflow/engine.py)
LangGraph 工作流编排，调用 `full_diagnosis()` 一站式诊断。

### [src/renderers/markdown_renderer.py](src/renderers/markdown_renderer.py)
Markdown 报告渲染器，包含：
- 双重处理明细表
- 权力结构推断章节
- 结构区间参照表

### [src/agents/__init__.py](src/agents/__init__.py)
LLM 客户端工厂：
- `create_llm()` - LangChain ChatOpenAI，用于自由文本输出 Agent
- `create_instructor_client()` - Instructor AsyncInstructor，用于结构化输出 Agent

## 配置项

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `OPENAI_API_KEY` | - | API Key (DeepSeek) |
| `model_name` | deepseek-chat | 模型名称 |
| `api_base_url` | https://api.deepseek.com | API 端点 |

## 许可证

MIT License
