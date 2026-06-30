"""
主权动力学多Agent系统 v3.1 — 可视化界面
========================================
基于 Streamlit 的交互式国家分析平台。
支持国家选择、报告生成、历史预览、Markdown 渲染。

启动方式：
    streamlit run app.py
"""
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# 确保项目根目录在路径中
sys.path.insert(0, str(Path(__file__).parent))

from src.data.countries import COUNTRIES_BY_REGION, get_all_countries, get_region_for_country
from src.models.data_models import AgentState
from src.workflow.engine import create_sovereign_dynamics_graph
from src.renderers.markdown_renderer import render_to_markdown

# ============================================================================
# 页面配置
# ============================================================================
st.set_page_config(
    page_title="主权动力学分析平台",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# 样式
# ============================================================================
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #1a237e 0%, #0d47a1 50%, #01579b 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        margin-bottom: 1.5rem;
    }
    .status-card {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .status-stable {
        background: #e8f5e9;
        border-left: 4px solid #4caf50;
    }
    .status-vulnerable {
        background: #fff3e0;
        border-left: 4px solid #ff9800;
    }
    .status-critical {
        background: #ffebee;
        border-left: 4px solid #f44336;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        border: 1px solid #e0e0e0;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1a237e;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #666;
        margin-top: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# 报告存储管理
# ============================================================================
REPORTS_DIR = Path(__file__).parent / "reports"


def get_saved_reports() -> list:
    """获取所有已保存的报告文件列表"""
    if not REPORTS_DIR.exists():
        return []
    reports = []
    for f in sorted(REPORTS_DIR.glob("*.md"), key=os.path.getmtime, reverse=True):
        # 解析文件名：{国家名}_{时间戳}.md
        stem = f.stem
        parts = stem.rsplit("_", 2)
        if len(parts) >= 3:
            country = "_".join(parts[:-2])
            timestamp = f"{parts[-2]}_{parts[-1]}"
        else:
            country = stem
            timestamp = "unknown"

        try:
            dt = datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
            time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            time_str = timestamp

        reports.append({
            "country": country,
            "filename": f.name,
            "path": str(f),
            "time": time_str,
            "size": f.stat().st_size
        })
    return reports


def read_report_content(filepath: str) -> str:
    """读取报告文件内容"""
    return Path(filepath).read_text(encoding="utf-8")


# ============================================================================
# 报告生成引擎
# ============================================================================
async def generate_report_async(country_name: str) -> dict:
    """异步调用 SD-MAS 引擎生成报告"""
    workflow = create_sovereign_dynamics_graph()
    initial_state = AgentState(country_name=country_name)

    result = await workflow.ainvoke(initial_state)

    errors = result.get("errors", [])
    final_report = result.get("final_report")

    return {
        "report": final_report,
        "errors": errors,
        "raw_state": result
    }


def run_generation(country_name: str):
    """同步包装器，在 Streamlit 中运行异步生成"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(generate_report_async(country_name))
    finally:
        loop.close()


# ============================================================================
# 辅助函数：从报告中提取指标
# ============================================================================
def extract_purity_from_report(report) -> dict:
    """从报告中提取纯度信息（从 calculation_result 中）"""
    if report is None or report.calculation_result is None:
        return {"endogenous": 0.0, "embedded": 0.0, "total": 0.0}

    calc = report.calculation_result
    if calc.base_purity is None:
        return {"endogenous": 0.0, "embedded": 0.0, "total": 0.0}

    purity = calc.base_purity
    return {
        "endogenous": getattr(purity, 'endogenous_purity', 0.0),
        "embedded": getattr(purity, 'embedded_purity', 0.0),
        "total": getattr(purity, 'total_purity', 0.0)
    }


# ============================================================================
# 主界面
# ============================================================================
def main():
    # 标题
    st.markdown('<div class="main-header">🌐 主权动力学分析平台</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Sovereign Dynamics Multi-Agent System v3.1 — '
        '基于物理力学范式的国家结构量化诊断引擎</div>',
        unsafe_allow_html=True
    )

    # =========================================================================
    # 侧边栏：国家选择 + 控制
    # =========================================================================
    with st.sidebar:
        st.markdown("## 🎯 分析控制台")
        st.markdown("---")

        # 地区选择
        all_regions = list(COUNTRIES_BY_REGION.keys())
        selected_region = st.selectbox(
            "筛选地区",
            ["全部地区"] + all_regions,
            key="region_filter"
        )

        # 国家列表
        if selected_region == "全部地区":
            country_list = get_all_countries()
        else:
            country_list = COUNTRIES_BY_REGION.get(selected_region, [])

        selected_country = st.selectbox(
            f"选择国家 ({len(country_list)}个)",
            country_list,
            key="country_selector"
        )

        if selected_country:
            region = get_region_for_country(selected_country)
            st.caption(f"📍 {region}")

        st.markdown("---")

        # 生成按钮
        col1, col2 = st.columns(2)
        with col1:
            generate_btn = st.button(
                "🚀 生成报告",
                type="primary",
                use_container_width=True,
                key="generate_btn"
            )
        with col2:
            demo_btn = st.button(
                "📊 离线演示",
                use_container_width=True,
                key="demo_btn"
            )

        st.markdown("---")

        # 系统信息
        st.markdown("### ⚙️ 系统信息")
        api_key = os.getenv("OPENAI_API_KEY", "")
        if api_key and api_key != "your-api-key-here" and api_key != "sk-your-deepseek-api-key-here":
            st.success("🟢 API 已配置")
            st.caption("模型: deepseek-chat")
        else:
            st.warning("🟡 请配置 API Key")
            st.caption("在 .env 文件中设置 OPENAI_API_KEY")

        st.caption(f"框架版本: SD-MAS v3.1")
        st.caption(f"分析国家: {len(get_all_countries())}个")

    # =========================================================================
    # 主区域：三栏布局
    # =========================================================================
    col_left, col_center, col_right = st.columns([1, 2, 1])

    with col_left:
        st.markdown("### 📋 历史报告")
        reports = get_saved_reports()

        if not reports:
            st.info("暂无历史报告\n\n选择国家并点击「生成报告」开始分析")
        else:
            # 按国家分组显示
            for report in reports[:20]:  # 显示最近20条
                with st.container():
                    st.markdown(f"""
                    <div style="padding:0.5rem; margin:0.25rem 0; border:1px solid #e0e0e0; border-radius:0.25rem; background:white;">
                        <strong>{report['country']}</strong><br>
                        <small style="color:#666;">{report['time']}</small>
                    </div>
                    """, unsafe_allow_html=True)

                    # 预览按钮
                    if st.button(f"📖 预览", key=f"preview_{report['filename']}", use_container_width=True):
                        content = read_report_content(report['path'])
                        st.session_state['preview_content'] = content
                        st.session_state['preview_country'] = report['country']
                        st.session_state['preview_time'] = report['time']
                        st.rerun()

    with col_center:
        st.markdown("### 📄 报告预览")

        # 检查是否有要预览的内容
        preview_content = st.session_state.get('preview_content', None)
        preview_country = st.session_state.get('preview_country', '')
        preview_time = st.session_state.get('preview_time', '')

        if preview_content:
            st.markdown(f"**{preview_country}** — {preview_time}")
            st.markdown("---")
            st.markdown(preview_content)
        else:
            st.info(
                "👈 从左侧历史报告列表点击「预览」查看报告\n\n"
                "或者选择国家后点击「生成报告」创建新报告"
            )

    with col_right:
        st.markdown("### 📊 快速指标")

        # 如果有生成结果，展示关键指标
        if 'last_generation_result' in st.session_state:
            result = st.session_state['last_generation_result']
            report = result.get('report')

            if report:
                bp = report.base_power_analysis
                sa = report.stability_assessment
                purity = extract_purity_from_report(report)

                # 状态卡片
                status = getattr(sa, 'status', 'N/A')
                if "HIGH" in status:
                    status_class = "status-stable"
                    status_emoji = "🟢"
                elif "CRITICAL" in status:
                    status_class = "status-critical"
                    status_emoji = "🔴"
                else:
                    status_class = "status-vulnerable"
                    status_emoji = "🟡"

                stability_type = getattr(sa, 'type', '')

                st.markdown(f"""
                <div class="status-card {status_class}">
                    <h4>{status_emoji} {status}</h4>
                    <p>{stability_type}</p>
                </div>
                """, unsafe_allow_html=True)

                # 指标卡片
                st.markdown("#### 基座势能")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{bp.total_base}</div>
                        <div class="metric-label">总基座 /10</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_b:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{bp.autonomous_control*100:.0f}%</div>
                        <div class="metric-label">自主统摄力</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("#### 基座纯度")
                col_c, col_d = st.columns(2)
                with col_c:
                    total_purity = purity['total']
                    color = "#f44336" if total_purity < 3.0 else "#4caf50"
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value" style="color:{color};">{total_purity}</div>
                        <div class="metric-label">总纯度 /10</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_d:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{purity['endogenous']}</div>
                        <div class="metric-label">内生纯度</div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("生成报告后将在此显示关键指标")

    # =========================================================================
    # 按钮动作处理
    # =========================================================================
    if generate_btn and selected_country:
        with st.spinner(f"🔄 正在分析 {selected_country}... 这可能需要 1-3 分钟"):
            try:
                result = run_generation(selected_country)

                if result['report']:
                    # 保存 Markdown 报告
                    reports_dir = REPORTS_DIR
                    reports_dir.mkdir(exist_ok=True)
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    md_filename = f"{selected_country}_{timestamp}.md"
                    md_path = reports_dir / md_filename

                    markdown_content = render_to_markdown(result['report'], str(md_path))

                    st.session_state['last_generation_result'] = result
                    st.session_state['preview_content'] = markdown_content
                    st.session_state['preview_country'] = selected_country
                    st.session_state['preview_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    st.success(f"✅ 报告已生成并保存: {md_filename}")
                    st.balloons()
                    st.rerun()
                else:
                    errors = result.get('errors', ['未知错误'])
                    st.error(f"❌ 生成失败: {errors}")
            except Exception as e:
                st.error(f"❌ 系统错误: {str(e)}")
                st.exception(e)

    if demo_btn:
        st.info("📊 离线演示：运行 `python demo_v3_capabilities.py` 查看三个理论验证场景")

    # =========================================================================
    # 页脚
    # =========================================================================
    st.markdown("---")
    st.markdown(
        "<small style='color:#999;'>主权动力学多Agent系统 v3.1 | "
        "基于物理力学范式的国家结构分析引擎 | "
        "模型: deepseek-chat</small>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
