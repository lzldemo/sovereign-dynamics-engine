import asyncio
import json
from datetime import datetime
from pathlib import Path
from src.models.data_models import AgentState
from src.workflow.engine import create_sovereign_dynamics_graph
from src.renderers.markdown_renderer import render_to_markdown


def log_step(step: str, message: str = "") -> None:
    timestamp = datetime.now().strftime("%H:%M:%S")
    prefix = f"[{timestamp}] [{step}]"
    if message:
        print(f"{prefix} {message}")
    else:
        print(prefix)


def print_separator(title: str = "") -> None:
    if title:
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}")
    else:
        print(f"\n{'='*60}")


async def main() -> None:
    print_separator("主权动力学多 Agent 系统 v3.0")
    log_step("启动", "系统初始化中...")

    log_step("构建", "正在构建 LangGraph 工作流...")
    app = create_sovereign_dynamics_graph()
    log_step("构建", "工作流构建完成")

    initial_state = AgentState(country_name="France")
    log_step("输入", f"目标国家: {initial_state.country_name}")

    print_separator("工作流执行开始")

    try:
        final_state = await app.ainvoke(
            initial_state,
            debug=False,
        )
    except Exception as e:
        log_step("错误", f"工作流执行失败: {str(e)}")
        return

    print_separator("工作流执行完成")

    errors = final_state.get("errors", [])
    if errors:
        log_step("错误", f"执行过程中发生 {len(errors)} 个错误:")
        for i, err in enumerate(errors, 1):
            print(f"  {i}. {err}")
        print()

    final_report = final_state.get("final_report")
    if final_report is not None:
        print_separator("最终诊断报告")
        report = final_report

        print(f"国家: {report.country_name}")
        print()

        print("【一、基座势能分析】")
        bp = report.base_power_analysis
        print(f"  内生基座:  {bp.domestic_base}")
        print(f"  外部嵌入:  {bp.embedded_base}")
        print(f"  总基座:    {bp.total_base}")
        print(f"  自主统摄力: {bp.autonomous_control}")
        print()

        print("【二、制度拓扑分析】")
        ia = report.institution_analysis
        print(f"  权力节点: {', '.join(ia.power_nodes)}")
        print(f"  拓扑类型: {ia.topology_type}")
        print(f"  寄生网络: {'是' if ia.has_parasitic_network else '否'}")
        print(f"  元共识强度: {ia.meta_consensus_strength}")
        print()

        print("【三、稳定性评估】")
        sa = report.stability_assessment
        for key, value in sa.items():
            print(f"  {key}: {value}")
        print()

        print("【四、风险预警】")
        for i, warning in enumerate(report.risk_warnings, 1):
            print(f"  {i}. {warning}")
        print()

        print("【五、政策建议】")
        for i, suggestion in enumerate(report.policy_suggestions, 1):
            print(f"  {i}. {suggestion}")
        print()

        # 生成 Markdown 报告文件
        reports_dir = Path(__file__).parent / "reports"
        reports_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md_filename = f"{final_report.country_name}_{timestamp}.md"
        md_path = reports_dir / md_filename

        markdown_content = render_to_markdown(report, str(md_path))

        print_separator("📄 Markdown 报告已生成")
        log_step(f"文件路径: {md_path}")
        log_step(f"文件大小: {len(markdown_content)} 字符")

        print_separator("原始 JSON 输出")
        print(json.dumps(report.model_dump(), ensure_ascii=False, indent=2))
    else:
        log_step("警告", "未生成最终诊断报告")

    print_separator("执行结束")


if __name__ == "__main__":
    asyncio.run(main())
