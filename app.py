"""Excel 智能分析与可视化应用 - 主入口"""

import streamlit as st
import pandas as pd

from components.data_loader import load_file, render_data_preview
from components.data_analyzer import render_full_analysis
from components.visualizer import render_chart_builder, render_quick_charts
from components.ai_query import render_ai_query


def main():
    st.set_page_config(
        page_title="Excel 智能分析",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("📊 Excel 智能分析与可视化")
    st.caption("上传 Excel / CSV 文件，自动分析数据、生成图表、AI 问答")

    # 侧边栏：文件上传
    with st.sidebar:
        st.header("📁 文件上传")
        uploaded_file = st.file_uploader(
            "选择文件",
            type=["xlsx", "xls", "csv"],
            help="支持 Excel 和 CSV 格式，最大 200MB",
        )

        if uploaded_file:
            st.success(f"✅ 已加载: {uploaded_file.name}")
            st.caption(f"文件大小: {uploaded_file.size / 1024:.1f} KB")

        st.divider()
        st.markdown("### 使用说明")
        st.markdown("""
        1. **上传** Excel 或 CSV 文件
        2. **预览** 数据基本信息
        3. **分析** 自动统计与质检
        4. **可视化** 交互式图表
        5. **AI 问答** 自然语言查询
        """)

    # 主内容区
    if uploaded_file is None:
        _render_welcome()
        return

    df = load_file(uploaded_file)
    if df is None:
        return

    # Tab 布局
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 数据预览", "📊 自动分析", "📈 可视化", "🤖 AI 问答"
    ])

    with tab1:
        render_data_preview(df)

    with tab2:
        render_full_analysis(df)

    with tab3:
        col1, col2 = st.columns(2)
        with col1:
            render_quick_charts(df)
        with col2:
            render_chart_builder(df)

    with tab4:
        render_ai_query(df)


def _render_welcome():
    """欢迎页面"""
    st.markdown("""
    ## 👋 欢迎使用 Excel 智能分析工具

    ### 功能一览

    | 功能 | 说明 |
    |---|---|
    | 📋 数据预览 | 行列信息、数据类型、缺失统计 |
    | 📊 自动分析 | 描述性统计、相关性矩阵、缺失值分析 |
    | 📈 交互式可视化 | 柱状图、折线图、散点图、饼图等 |
    | 🤖 AI 问答 | 用自然语言提问，自动生成分析结果 |

    ### 快速开始

    👈 **点击左侧「选择文件」上传 Excel 或 CSV 文件**

    ---

    ### 支持的文件格式
    - `.xlsx` / `.xls` — Excel 文件（支持多工作表）
    - `.csv` — CSV 文件（自动检测编码）
    """)

    # 示例数据
    if st.button("🎯 使用示例数据体验"):
        df = pd.DataFrame({
            "月份": ["1月", "2月", "3月", "4月", "5月", "6月"],
            "销售额": [12000, 15000, 13500, 18000, 22000, 19500],
            "成本": [8000, 9500, 8800, 11000, 14000, 12500],
            "利润": [4000, 5500, 4700, 7000, 8000, 7000],
            "地区": ["华东", "华南", "华东", "华北", "华南", "华北"],
        })
        st.session_state["demo_df"] = df
        st.rerun()

    if "demo_df" in st.session_state:
        df = st.session_state["demo_df"]
        tab1, tab2, tab3, tab4 = st.tabs([
            "📋 数据预览", "📊 自动分析", "📈 可视化", "🤖 AI 问答"
        ])
        with tab1:
            render_data_preview(df)
        with tab2:
            render_full_analysis(df)
        with tab3:
            render_chart_builder(df)
        with tab4:
            render_ai_query(df)


if __name__ == "__main__":
    main()
