"""交互式可视化模块"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


CHART_TYPES = {
    "柱状图": "bar",
    "折线图": "line",
    "散点图": "scatter",
    "饼图": "pie",
    "箱线图": "box",
    "直方图": "histogram",
    "面积图": "area",
}


def _build_chart(df: pd.DataFrame, chart_type: str, x: str, y: str, color: str | None, title: str):
    """根据类型构建 Plotly 图表"""
    color_col = color if color and color != "无" else None

    if chart_type == "bar":
        fig = px.bar(df, x=x, y=y, color=color_col, title=title)
    elif chart_type == "line":
        fig = px.line(df, x=x, y=y, color=color_col, title=title)
    elif chart_type == "scatter":
        fig = px.scatter(df, x=x, y=y, color=color_col, title=title)
    elif chart_type == "pie":
        fig = px.pie(df, names=x, values=y, title=title)
    elif chart_type == "box":
        fig = px.box(df, x=x, y=y, color=color_col, title=title)
    elif chart_type == "histogram":
        fig = px.histogram(df, x=x, color=color_col, title=title)
    elif chart_type == "area":
        fig = px.area(df, x=x, y=y, color=color_col, title=title)
    else:
        fig = px.bar(df, x=x, y=y, title=title)

    fig.update_layout(
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=40),
        height=500,
    )
    return fig


def render_chart_builder(df: pd.DataFrame):
    """交互式图表构建器"""
    st.subheader("📈 交互式可视化")

    columns = df.columns.tolist()
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    all_cols = columns

    col1, col2, col3 = st.columns(3)
    with col1:
        chart_name = st.selectbox("图表类型", list(CHART_TYPES.keys()), key="chart_type")
        chart_type = CHART_TYPES[chart_name]
    with col2:
        x_col = st.selectbox("X 轴", all_cols, key="x_col")
    with col3:
        if chart_type == "pie":
            y_col = st.selectbox("数值列", numeric_cols, key="y_col") if numeric_cols else None
        elif chart_type == "histogram":
            y_col = None
        else:
            y_col = st.selectbox("Y 轴", numeric_cols, key="y_col") if numeric_cols else None

    col4, col5 = st.columns(2)
    with col4:
        color_col = st.selectbox("分组颜色 (可选)", ["无"] + all_cols, key="color_col")
    with col5:
        chart_title = st.text_input("图表标题", value=f"{chart_name} - {x_col}", key="chart_title")

    if st.button("生成图表", type="primary", key="gen_chart"):
        if chart_type not in ("pie", "histogram") and y_col is None:
            st.warning("请选择 Y 轴列")
            return
        if chart_type == "pie" and y_col is None:
            st.warning("饼图需要选择数值列")
            return

        fig = _build_chart(df, chart_type, x_col, y_col or x_col, color_col, chart_title)
        st.plotly_chart(fig, use_container_width=True)

        # 数据筛选
        with st.expander("数据筛选"):
            filter_col = st.selectbox("筛选列", all_cols, key="filter_col")
            if filter_col in numeric_cols:
                min_val, max_val = float(df[filter_col].min()), float(df[filter_col].max())
                if min_val != max_val:
                    range_val = st.slider(
                        "范围", min_val, max_val,
                        (min_val, max_val), key="filter_range",
                    )
                    filtered = df[df[filter_col].between(*range_val)]
                    st.caption(f"筛选后: {len(filtered)} 行")
                    fig2 = _build_chart(filtered, chart_type, x_col, y_col or x_col, color_col, chart_title + " (筛选后)")
                    st.plotly_chart(fig2, use_container_width=True)
            else:
                unique_vals = df[filter_col].dropna().unique().tolist()
                selected = st.multiselect("选择值", unique_vals, default=unique_vals[:5], key="filter_vals")
                if selected:
                    filtered = df[df[filter_col].isin(selected)]
                    st.caption(f"筛选后: {len(filtered)} 行")
                    fig2 = _build_chart(filtered, chart_type, x_col, y_col or x_col, color_col, chart_title + " (筛选后)")
                    st.plotly_chart(fig2, use_container_width=True)


def render_quick_charts(df: pd.DataFrame):
    """快速生成自动推荐图表"""
    st.subheader("⚡ 快速图表")

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not numeric_cols:
        st.info("没有数值列，无法生成图表")
        return

    # 自动推荐：数值列直方图
    selected_num = st.selectbox("选择数值列", numeric_cols, key="quick_num_col")
    if selected_num:
        fig = px.histogram(df, x=selected_num, title=f"{selected_num} 分布", marginal="box")
        st.plotly_chart(fig, use_container_width=True)

    # 分类列柱状图
    if categorical_cols:
        selected_cat = st.selectbox("选择分类列", categorical_cols, key="quick_cat_col")
        if selected_cat:
            counts = df[selected_cat].value_counts().head(20)
            fig = px.bar(x=counts.index.astype(str), y=counts.values,
                         title=f"{selected_cat} 频次 Top 20", labels={"x": selected_cat, "y": "数量"})
            st.plotly_chart(fig, use_container_width=True)
