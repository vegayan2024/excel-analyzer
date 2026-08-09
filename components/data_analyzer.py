"""自动数据分析模块"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


def classify_columns(df: pd.DataFrame) -> dict:
    """将列按数据类型分类"""
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    datetime_cols = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
    bool_cols = df.select_dtypes(include=["bool"]).columns.tolist()

    # 尝试将 object 列解析为日期
    for col in text_cols[:]:
        try:
            parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
            if parsed.notna().sum() > len(df) * 0.5:
                datetime_cols.append(col)
                text_cols.remove(col)
        except Exception:
            pass

    # 低唯一值的文本列视为分类
    categorical_cols = [c for c in text_cols if df[c].nunique() < min(20, len(df) * 0.1)]

    return {
        "numeric": numeric_cols,
        "text": text_cols,
        "datetime": datetime_cols,
        "categorical": categorical_cols,
        "bool": bool_cols,
    }


def render_descriptive_stats(df: pd.DataFrame):
    """描述性统计"""
    st.subheader("📊 描述性统计")
    numeric_df = df.select_dtypes(include=["number"])
    if numeric_df.empty:
        st.info("没有数值列可供统计")
        return

    stats = numeric_df.describe().T
    stats["中位数"] = numeric_df.median()
    stats["众数"] = numeric_df.mode().iloc[0] if not numeric_df.mode().empty else None
    stats["偏度"] = numeric_df.skew()
    stats["峰度"] = numeric_df.kurtosis()
    stats = stats.round(4)
    st.dataframe(stats, use_container_width=True)


def render_missing_analysis(df: pd.DataFrame):
    """缺失值分析"""
    st.subheader("🔍 缺失值分析")
    missing = df.isna().sum()
    if missing.sum() == 0:
        st.success("✅ 数据完整，没有缺失值")
        return

    missing_pct = (missing / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        "列名": missing.index,
        "缺失数量": missing.values,
        "缺失比例(%)": missing_pct.values,
    }).query("缺失数量 > 0").sort_values("缺失比例(%)", ascending=False)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.dataframe(missing_df, use_container_width=True)
    with col2:
        fig = px.bar(
            missing_df, x="列名", y="缺失比例(%)",
            title="各列缺失比例", color="缺失比例(%)",
            color_continuous_scale="Reds",
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)


def render_correlation_matrix(df: pd.DataFrame):
    """相关性矩阵"""
    st.subheader("📐 相关性矩阵")
    numeric_df = df.select_dtypes(include=["number"])
    if numeric_df.shape[1] < 2:
        st.info("需要至少 2 个数值列才能计算相关性")
        return

    corr = numeric_df.corr().round(3)
    fig = px.imshow(
        corr, text_auto=True, aspect="auto",
        color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
        title="数值列相关性热力图",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_full_analysis(df: pd.DataFrame):
    """渲染完整分析面板"""
    col_types = classify_columns(df)

    # 概览卡片
    st.subheader("📋 数据概览")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("数值列", len(col_types["numeric"]))
    c2.metric("文本列", len(col_types["text"]))
    c3.metric("日期列", len(col_types["datetime"]))
    c4.metric("分类列", len(col_types["categorical"]))

    render_descriptive_stats(df)
    render_missing_analysis(df)
    render_correlation_matrix(df)

    # 数据类型分布饼图
    with st.expander("数据类型分布"):
        type_counts = {
            "数值": len(col_types["numeric"]),
            "文本": len(col_types["text"]),
            "日期": len(col_types["datetime"]),
            "布尔": len(col_types["bool"]),
        }
        type_counts = {k: v for k, v in type_counts.items() if v > 0}
        if type_counts:
            fig = px.pie(
                values=list(type_counts.values()),
                names=list(type_counts.keys()),
                title="列数据类型分布",
            )
            st.plotly_chart(fig, use_container_width=True)
