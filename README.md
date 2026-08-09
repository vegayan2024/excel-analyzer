# 📊 Excel 智能分析与可视化

基于 Streamlit 的 Excel/CSV 数据分析工具，支持自动统计、交互式图表、AI 自然语言查询。

## 功能

- **数据预览** — 文件上传、Sheet 选择、行列统计、编码检测
- **自动分析** — 描述性统计、缺失值分析、相关性矩阵、数据类型分类
- **交互式可视化** — 柱状图、折线图、散点图、饼图、箱线图、直方图、面积图
- **AI 问答** — 集成 PandasAI，自然语言提问自动生成分析结果

## 快速开始

```bash
cd c:\AI\excel-analyzer

# 安装依赖
pip install -r requirements.txt

# 启动应用
streamlit run app.py
```

浏览器自动打开 `http://localhost:8501`。

## 可选：启用 AI 问答

```bash
pip install pandasai
```

安装后在应用的「AI 问答」tab 中即可使用自然语言查询。

## 项目结构

```
excel-analyzer/
├── app.py                  # 主入口
├── requirements.txt        # 依赖
├── components/
│   ├── data_loader.py      # 文件上传与数据加载
│   ├── data_analyzer.py    # 自动数据分析
│   ├── visualizer.py       # 交互式可视化
│   └── ai_query.py         # 自然语言查询
└── .streamlit/
    └── config.toml         # Streamlit 配置
```
