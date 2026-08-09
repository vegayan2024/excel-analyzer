"""自然语言查询模块 - 基于 PandasAI"""

import pandas as pd
import streamlit as st


def _try_import_pandasai():
    """尝试导入 PandasAI，失败则返回 None"""
    try:
        from pandasai import SmartDataframe
        return SmartDataframe
    except ImportError:
        return None


def _try_import_pandasai_agent():
    """尝试导入 PandasAI Agent"""
    try:
        from pandasai import Agent
        return Agent
    except ImportError:
        return None


def render_ai_query(df: pd.DataFrame):
    """渲染 AI 查询界面"""
    st.subheader("🤖 自然语言查询")
    st.caption("用自然语言提问，AI 会自动生成分析代码并返回结果")

    # 检查 PandasAI 是否可用
    SmartDataframe = _try_import_pandasai()
    Agent = _try_import_pandasai_agent()

    if SmartDataframe is None and Agent is None:
        st.warning("⚠️ PandasAI 未安装，请运行: `pip install pandasai`")
        st.info("安装后重启应用即可使用 AI 查询功能")
        _render_manual_query(df)
        return

    # API Key 输入（可选，PandasAI 2.x 需要）
    with st.expander("⚙️ AI 配置"):
        api_key = st.text_input(
            "OpenAI API Key (可选，留空使用本地模型)",
            type="password", key="api_key",
        )
        st.caption("如果不填，PandasAI 将使用内置的本地分析能力")

    # 历史记录
    if "ai_history" not in st.session_state:
        st.session_state.ai_history = []

    # 输入框
    question = st.text_input(
        "输入你的问题",
        placeholder="例如: 哪个产品的销售额最高？显示前10名的柱状图",
        key="ai_question",
    )

    col1, col2 = st.columns([1, 5])
    with col1:
        ask_btn = st.button("提问", type="primary", key="ask_btn")
    with col2:
        if st.button("清空历史", key="clear_history"):
            st.session_state.ai_history = []
            st.rerun()

    if ask_btn and question:
        _process_query(df, question, api_key, Agent, SmartDataframe)

    # 显示历史
    if st.session_state.ai_history:
        st.divider()
        for i, item in enumerate(reversed(st.session_state.ai_history)):
            with st.expander(f"Q: {item['question'][:60]}...", expanded=(i == 0)):
                st.markdown(f"**问题:** {item['question']}")
                st.markdown(f"**回答:** {item['answer']}")


def _process_query(df: pd.DataFrame, question: str, api_key: str, Agent, SmartDataframe):
    """处理用户查询"""
    with st.spinner("AI 正在分析..."):
        try:
            if Agent is not None:
                # PandasAI 2.x Agent 模式
                kwargs = {}
                if api_key:
                    kwargs["config"] = {"api_key": api_key}
                agent = Agent([df], **kwargs)
                result = agent.chat(question)
            elif SmartDataframe is not None:
                # PandasAI 1.x SmartDataframe 模式
                kwargs = {}
                if api_key:
                    kwargs["config"] = {"api_key": api_key}
                sdf = SmartDataframe(df, **kwargs)
                result = sdf.chat(question)
            else:
                result = "PandasAI 未正确安装"

            answer = str(result) if result is not None else "无法生成结果"
            st.success(answer)

            # 保存历史
            st.session_state.ai_history.append({
                "question": question,
                "answer": answer,
            })

        except Exception as e:
            st.error(f"查询失败: {e}")
            st.session_state.ai_history.append({
                "question": question,
                "answer": f"错误: {e}",
            })


def _render_manual_query(df: pd.DataFrame):
    """无 PandasAI 时提供手动查询功能"""
    st.subheader("📝 手动代码查询")
    st.caption("PandasAI 不可用时，可以手动编写 pandas 代码分析数据")

    code = st.text_area(
        "输入 pandas 代码（变量 `df` 已就绪）",
        value='''# 示例：查看前5行
df.head()

# 示例：按某列分组统计
# df.groupby("列名").sum()

# 示例：筛选条件
# df[df["列名"] > 100]''',
        height=200, key="manual_code",
    )

    if st.button("执行代码", key="exec_code"):
        try:
            local_vars = {"df": df, "pd": pd}
            exec(code, {}, local_vars)
            # 尝试获取最后一个表达式的结果
            result = eval(code, {}, local_vars) if "\n" not in code.strip() else None
            if result is not None:
                if isinstance(result, pd.DataFrame):
                    st.dataframe(result, use_container_width=True)
                else:
                    st.write(result)
            else:
                st.success("代码执行完成")
        except Exception as e:
            st.error(f"执行错误: {e}")
