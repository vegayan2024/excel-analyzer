"""文件上传与数据加载模块"""

import pandas as pd
import chardet
import streamlit as st


def detect_encoding(file_bytes: bytes) -> str:
    """检测文件编码"""
    result = chardet.detect(file_bytes)
    return result.get("encoding", "utf-8") or "utf-8"


def load_file(uploaded_file) -> pd.DataFrame | None:
    """加载上传的文件，返回 DataFrame"""
    if uploaded_file is None:
        return None

    name = uploaded_file.name.lower()
    file_bytes = uploaded_file.read()

    try:
        if name.endswith(".csv"):
            encoding = detect_encoding(file_bytes)
            df = pd.read_csv(pd.io.common.BytesIO(file_bytes), encoding=encoding)
        elif name.endswith((".xlsx", ".xls")):
            xls = pd.ExcelFile(pd.io.common.BytesIO(file_bytes))
            sheet = st.selectbox("选择工作表", xls.sheet_names, key="sheet_selector")
            df = pd.read_excel(xls, sheet_name=sheet)
        else:
            st.error(f"不支持的文件格式: {name}")
            return None
        return df
    except Exception as e:
        st.error(f"文件读取失败: {e}")
        return None


def render_data_preview(df: pd.DataFrame):
    """渲染数据预览信息"""
    col1, col2, col3 = st.columns(3)
    col1.metric("行数", f"{df.shape[0]:,}")
    col2.metric("列数", f"{df.shape[1]:,}")
    col3.metric("内存占用", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")

    st.subheader("数据预览")
    st.dataframe(df.head(100), use_container_width=True)

    with st.expander("列信息详情"):
        info_df = pd.DataFrame({
            "列名": df.columns,
            "数据类型": df.dtypes.values,
            "非空数量": df.notna().sum().values,
            "缺失数量": df.isna().sum().values,
            "缺失比例": (df.isna().sum() / len(df) * 100).round(2).astype(str) + "%",
            "唯一值数": df.nunique().values,
        })
        st.dataframe(info_df, use_container_width=True)
