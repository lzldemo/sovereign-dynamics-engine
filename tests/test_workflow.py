import json
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from src.models.data_models import (
    AgentState,
    QuantOutput,
    InstitutionOutput,
    CalculationResult,
    BasePowerResult,
    PurityCheckResult,
    StabilityDiagnosisResult,
    PowerStructureResult,
    ProbeResult,
    RedTeamResult,
    AnomalyResult,
    DiagnosisReport,
)
from src.algorithms.v3_calculator import (
    calculate_base_power,
    calculate_base_purity,
    check_base_purity,
    diagnose_stability,
    infer_power_structure,
)
from src.workflow.engine import calculate_node, create_sovereign_dynamics_graph


NORMAL_QUANT_DATA = {
    "military_power": 8.0,
    "fiscal_power": 7.0,
    "bureaucratic_control": 6.0,
    "foreign_aid": 5.0,
    "military_presence": 4.0,
    "ngo_influence": 3.0,
    "endogenous_purity": 6.0,
    "embedded_purity": 2.5,
    "analysis_rationale": "推理过程：1)军事力量：核大国地位，常规军力全球前五；2)财政力量：GDP全球第七，债务水平较高；3)官僚控制力：中央集权度中等，地方有一定自主权；4)外援规模：欧盟援助占比约3%；5)外部军事存在：美军基地少量存在；6)NGO影响力：境外NGO活动受监管；7)内生纯度：本国自主统治秩序的有效强制力较强，国家机构运转良好；8)外来嵌入纯度：外部势力植入的有效强制力有限，主要体现在少量军事存在和NGO活动。",
}

LOW_PURITY_QUANT_DATA = {
    "military_power": 8.0,
    "fiscal_power": 7.0,
    "bureaucratic_control": 6.0,
    "foreign_aid": 5.0,
    "military_presence": 4.0,
    "ngo_influence": 3.0,
    "endogenous_purity": 1.5,
    "embedded_purity": 1.0,
    "analysis_rationale": "推理过程：低纯度场景。1)军事力量：常规军力较强；2)财政力量：GDP中等；3)官僚控制力：执行力有限；4)外援规模：依赖外部援助；5)外部军事存在：外国驻军较多；6)NGO影响力：境外NGO渗透深；7)内生纯度：本国自主统治秩序的有效强制力极弱，多股武装力量并存，国家无法垄断暴力；8)外来嵌入纯度：外部势力植入的有效强制力也有限，未能形成有效统治秩序。",
}


MOCK_INSTITUTION_OUTPUT = {
    "power_nodes": ["军方", "政府", "议会"],
    "topology_type": "S-T混合型",
    "has_parasitic_network": False,
    "meta_consensus_strength": "中",
    "analysis_rationale": "推理过程：1)权力节点识别：军方掌握暴力工具，政府掌握行政权，议会掌握立法权，三者相互制衡；2)拓扑类型判定：总统制下行政权集中(S型特征)，但议会和司法系统有独立地位(T型特征)，故为S-T混合型而非多极网状型（权力节点数有限且有核心）；3)寄生网络检测：反腐机制相对健全，未发现系统性寄生网络；4)元共识强度：意识形态存在左右分歧，但共和制度认同度高，精英共识中等。",
}

MOCK_PROBE_OUTPUT = {
    "risk_signals": [
        "近期抗议活动频率上升",
        "地方政府债务率攀升",
        "反对派领导人支持率增长",
    ]
}

MOCK_REDTEAM_OUTPUT = {
    "shock_scenarios": [
        {
            "scenario": "主要贸易伙伴经济衰退，出口骤降30%",
            "impact_assessment": "财政收入大幅下降，失业率上升，社会稳定压力增大",
        },
        {
            "scenario": "邻国爆发武装冲突，难民涌入",
            "impact_assessment": "边境安全压力增大，财政负担加重，民族主义情绪抬头",
        },
    ],
    "worst_case_stability": "中度压力",
}

MOCK_ANOMALY_OUTPUT = {
    "is_anomalous": False,
    "anomaly_description": "",
    "potential_new_insight": "",
}

MOCK_DIAGNOSIS_REPORT = {
    "country_name": "France",
    "executive_summary": "法国作为欧盟核心成员国，基座势能总规模达11.2（内生7.2+外部嵌入4.0），处于高稳态区间。Quant分析显示其军事力量依托核威慑和常规军力全球前五，财政力量GDP全球第七但债务水平较高，官僚控制力中央集权度中等。Institution分析判定其为S-T混合型拓扑结构——总统制下行政权集中(S型特征)，但议会和司法系统有独立地位(T型特征)，区别于多极网状型（权力节点数有限且有核心）。元共识强度中等，意识形态左右分歧但共和制度认同度高。总体稳定性良好，但需关注社会极化和财政可持续性风险。",
    "base_power_analysis": {
        "domestic_base": 7.2,
        "embedded_base": 4.0,
        "total_base": 11.2,
        "autonomous_control": 0.64,
    },
    "institution_analysis": {
        "power_nodes": ["军方", "政府", "议会"],
        "topology_type": "S-T混合型",
        "has_parasitic_network": False,
        "meta_consensus_strength": "中",
        "analysis_rationale": "推理过程：1)权力节点识别：军方掌握暴力工具，政府掌握行政权，议会掌握立法权，三者相互制衡；2)拓扑类型判定：总统制下行政权集中(S型特征)，但议会和司法系统有独立地位(T型特征)，故为S-T混合型而非多极网状型（权力节点数有限且有核心）；3)寄生网络检测：反腐机制相对健全，未发现系统性寄生网络；4)元共识强度：意识形态存在左右分歧，但共和制度认同度高，精英共识中等。",
    },
    "stability_assessment": {
        "status": "HIGH_STABILITY",
        "type": "高稳态中自主",
    },
    "risk_warnings": [
        "社会极化趋势加剧",
        "财政可持续性压力",
        "欧盟一体化进程不确定性",
    ],
    "policy_suggestions": [
        "强化中间阶层扶持政策",
        "推进财政结构性改革",
        "加强欧盟内部协调机制",
    ],
}


def _make_mock_chain(mock_response_dict):
    mock_chain = MagicMock()
    mock_chain.ainvoke = AsyncMock(return_value=mock_response_dict)
    return mock_chain


def _make_mock_str_chain(mock_response_dict):
    mock_chain = MagicMock()
    mock_chain.ainvoke = AsyncMock(return_value=json.dumps(mock_response_dict, ensure_ascii=False))
    return mock_chain


def _make_mock_instructor_client(response_model_instance):
    mock_client = MagicMock()
    mock_chat = MagicMock()
    mock_completions = MagicMock()
    mock_completions.create = AsyncMock(return_value=response_model_instance)
    mock_chat.completions = mock_completions
    mock_client.chat = mock_chat
    return mock_client


class TestCalculateNode:
    def test_normal_case_calculation(self):
        state = AgentState(country_name="France")
        state.quant_output = QuantOutput(**NORMAL_QUANT_DATA)

        result = calculate_node(state)

        assert "calculation_result" in result
        cr = result["calculation_result"]

        expected_power = calculate_base_power(NORMAL_QUANT_DATA)
        expected_purity = calculate_base_purity(NORMAL_QUANT_DATA)
        expected_purity_check = check_base_purity(expected_purity)
        expected_stability = diagnose_stability(
            expected_power["total_base"],
            expected_power["autonomous_control"],
            expected_purity_check,
        )

        assert cr.base_power.domestic_base == expected_power["domestic_base"]
        assert cr.base_power.embedded_base == expected_power["embedded_base"]
        assert cr.base_power.total_base == expected_power["total_base"]
        assert cr.base_power.autonomous_control == expected_power["autonomous_control"]
        assert cr.base_purity.endogenous_purity == expected_purity["endogenous_purity"]
        assert cr.base_purity.embedded_purity == expected_purity["embedded_purity"]
        assert cr.base_purity.embedded_discount == expected_purity["embedded_discount"]
        assert cr.base_purity.embedded_effective == expected_purity["embedded_effective"]
        assert cr.base_purity.raw_total == expected_purity["raw_total"]
        assert cr.base_purity.total_purity == expected_purity["total_purity"]
        assert cr.purity_check.status == expected_purity_check["status"]
        assert cr.stability.status == expected_stability["status"]
        assert cr.stability.type == expected_stability["type"]
        assert cr.power_structure.structure_type != ""
        assert cr.power_structure.sub_type != ""

    def test_missing_quant_output(self):
        state = AgentState(country_name="France")

        result = calculate_node(state)

        assert "calculation_result" not in result
        assert "errors" in result
        assert len(result["errors"]) == 1
        assert "Quant 数据缺失" in result["errors"][0]

    def test_fuse_trigger_calculation(self):
        state = AgentState(country_name="TestCountry")
        state.quant_output = QuantOutput(**LOW_PURITY_QUANT_DATA)

        result = calculate_node(state)

        assert "calculation_result" in result
        cr = result["calculation_result"]

        assert cr.base_purity.total_purity < 3.0
        assert cr.base_purity.raw_total < 3.0
        assert cr.base_purity.embedded_discount == 1.0
        assert cr.purity_check.status == "CRITICAL"
        assert "结构性死锁" in cr.purity_check.diagnosis
        assert cr.purity_check.risk_level == "高"
        assert cr.purity_check.actionable is False
        assert cr.stability.status == "CRITICAL"
        assert cr.power_structure.structure_type == "无有效结构"
        assert cr.power_structure.sub_type == "结构性死锁"

    def test_power_structure_inference(self):
        """测试权力结构推断"""
        from src.algorithms.v3_calculator import infer_power_structure

        result = infer_power_structure("多极网状型", 3.5, 1.5)
        assert result["structure_type"] == "环形"
        assert "下限" in result["sub_type"]

        result = infer_power_structure("S-T混合型", 6.5, 4.0)
        assert result["structure_type"] == "图型"
        assert "甜区" in result["sub_type"]

        result = infer_power_structure("S型", 8.5, 7.0)
        assert result["structure_type"] == "星型"

        result = infer_power_structure("T型", 2.0, 0.5)
        assert result["structure_type"] == "无有效结构"


class TestFullWorkflow:
    @pytest.mark.asyncio
    async def test_workflow_completes_successfully(self):
        quant_output = QuantOutput(**NORMAL_QUANT_DATA)
        institution_output = InstitutionOutput(**MOCK_INSTITUTION_OUTPUT)

        with patch("src.agents.quant.create_instructor_client", return_value=_make_mock_instructor_client(quant_output)), \
             patch("src.agents.institution.create_instructor_client", return_value=_make_mock_instructor_client(institution_output)), \
             patch("src.agents.probe.create_probe_chain", return_value=_make_mock_str_chain(MOCK_PROBE_OUTPUT["risk_signals"])), \
             patch("src.agents.redteam.create_redteam_chain", return_value=_make_mock_str_chain(MOCK_REDTEAM_OUTPUT)), \
             patch("src.agents.anomaly.create_anomaly_chain", return_value=_make_mock_str_chain(MOCK_ANOMALY_OUTPUT)), \
             patch("src.agents.chief.create_chief_chain", return_value=_make_mock_str_chain(MOCK_DIAGNOSIS_REPORT)):

            app = create_sovereign_dynamics_graph()
            initial_state = AgentState(country_name="France")

            result_dict = await app.ainvoke(initial_state)
            final_state = AgentState(**result_dict)

            assert final_state.final_report is not None
            assert final_state.final_report.country_name == "France"
            assert isinstance(final_state.final_report.risk_warnings, list)
            assert isinstance(final_state.final_report.policy_suggestions, list)

    @pytest.mark.asyncio
    async def test_workflow_populates_all_segments(self):
        quant_output = QuantOutput(**NORMAL_QUANT_DATA)
        institution_output = InstitutionOutput(**MOCK_INSTITUTION_OUTPUT)

        with patch("src.agents.quant.create_instructor_client", return_value=_make_mock_instructor_client(quant_output)), \
             patch("src.agents.institution.create_instructor_client", return_value=_make_mock_instructor_client(institution_output)), \
             patch("src.agents.probe.create_probe_chain", return_value=_make_mock_str_chain(MOCK_PROBE_OUTPUT["risk_signals"])), \
             patch("src.agents.redteam.create_redteam_chain", return_value=_make_mock_str_chain(MOCK_REDTEAM_OUTPUT)), \
             patch("src.agents.anomaly.create_anomaly_chain", return_value=_make_mock_str_chain(MOCK_ANOMALY_OUTPUT)), \
             patch("src.agents.chief.create_chief_chain", return_value=_make_mock_str_chain(MOCK_DIAGNOSIS_REPORT)):

            app = create_sovereign_dynamics_graph()
            initial_state = AgentState(country_name="France")

            result_dict = await app.ainvoke(initial_state)
            final_state = AgentState(**result_dict)

            assert final_state.quant_output is not None
            assert final_state.institution_output is not None
            assert final_state.calculation_result is not None
            assert final_state.probe_result is not None
            assert final_state.redteam_result is not None
            assert final_state.anomaly_result is not None
            assert final_state.final_report is not None

    @pytest.mark.asyncio
    async def test_workflow_fuse_scenario(self):
        quant_output = QuantOutput(**LOW_PURITY_QUANT_DATA)
        institution_output = InstitutionOutput(**MOCK_INSTITUTION_OUTPUT)

        mock_chief_fuse_report = dict(MOCK_DIAGNOSIS_REPORT)
        mock_chief_fuse_report["stability_assessment"] = {
            "status": "CRITICAL",
            "type": "结构性死锁",
        }

        with patch("src.agents.quant.create_instructor_client", return_value=_make_mock_instructor_client(quant_output)), \
             patch("src.agents.institution.create_instructor_client", return_value=_make_mock_instructor_client(institution_output)), \
             patch("src.agents.probe.create_probe_chain", return_value=_make_mock_str_chain(MOCK_PROBE_OUTPUT["risk_signals"])), \
             patch("src.agents.redteam.create_redteam_chain", return_value=_make_mock_str_chain(MOCK_REDTEAM_OUTPUT)), \
             patch("src.agents.anomaly.create_anomaly_chain", return_value=_make_mock_str_chain(MOCK_ANOMALY_OUTPUT)), \
             patch("src.agents.chief.create_chief_chain", return_value=_make_mock_str_chain(mock_chief_fuse_report)):

            app = create_sovereign_dynamics_graph()
            initial_state = AgentState(country_name="TestCountry")

            result_dict = await app.ainvoke(initial_state)
            final_state = AgentState(**result_dict)

            assert final_state.calculation_result is not None
            assert final_state.calculation_result.base_purity.total_purity < 3.0
            assert final_state.calculation_result.purity_check.status == "CRITICAL"

            assert final_state.final_report is not None
            assert final_state.final_report.stability_assessment.status == "CRITICAL"

    @pytest.mark.asyncio
    async def test_workflow_no_crash_on_chief_failure(self):
        quant_output = QuantOutput(**NORMAL_QUANT_DATA)
        institution_output = InstitutionOutput(**MOCK_INSTITUTION_OUTPUT)

        bad_chain = MagicMock()
        bad_chain.ainvoke = AsyncMock(side_effect=Exception("LLM timeout"))

        with patch("src.agents.quant.create_instructor_client", return_value=_make_mock_instructor_client(quant_output)), \
             patch("src.agents.institution.create_instructor_client", return_value=_make_mock_instructor_client(institution_output)), \
             patch("src.agents.probe.create_probe_chain", return_value=_make_mock_str_chain(MOCK_PROBE_OUTPUT["risk_signals"])), \
             patch("src.agents.redteam.create_redteam_chain", return_value=_make_mock_str_chain(MOCK_REDTEAM_OUTPUT)), \
             patch("src.agents.anomaly.create_anomaly_chain", return_value=_make_mock_str_chain(MOCK_ANOMALY_OUTPUT)), \
             patch("src.agents.chief.create_chief_chain", return_value=bad_chain):

            app = create_sovereign_dynamics_graph()
            initial_state = AgentState(country_name="France")

            result_dict = await app.ainvoke(initial_state)
            final_state = AgentState(**result_dict)

            assert final_state.final_report is None
            assert len(final_state.errors) > 0
            assert any("Chief Agent 执行失败" in err for err in final_state.errors)
