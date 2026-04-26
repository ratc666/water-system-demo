import streamlit as st
import numpy as np
import plotly.graph_objects as go

# 1. 页面基础设置
st.set_page_config(
    page_title="地下水模拟可视化工具",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. 标题和介绍
st.title("💧 地下水动力学模拟（实时调参版）")
st.markdown("""
这个工具可以实时调整参数，查看地下水水位变化的动态结果。
""")

# 3. 侧边栏：可调整的参数（你可以根据自己的模型需求增删）
st.sidebar.header("⚙️ 模拟参数设置")

# 渗透系数（连续可调，滑块形式）
K = st.sidebar.slider(
    "渗透系数 K (m/d)",
    min_value=0.1,
    max_value=10.0,
    value=1.0,
    step=0.1,
    help="影响地下水流动速度，数值越大，水流动越快"
)

# 初始水位高度（数值输入）
h0 = st.sidebar.number_input(
    "初始水位高度 h₀ (m)",
    min_value=0.0,
    max_value=100.0,
    value=50.0,
    step=1.0,
    help="含水层的初始水位"
)

# 含水层长度（数值输入）
L = st.sidebar.number_input(
    "含水层长度 L (m)",
    min_value=10,
    max_value=1000,
    value=100,
    step=10,
    help="模拟区域的长度"
)

# 时间步数（下拉框选择）
time_steps = st.sidebar.selectbox(
    "模拟时间步数",
    [10, 50, 100, 200],
    index=2,
    help="时间步越多，曲线越平滑"
)

# 4. 核心模拟计算（示例：指数衰减的水位模型，你可以替换成自己的公式）
def simulate_groundwater(K, h0, L, time_steps):
    x = np.linspace(0, L, time_steps)
    # 示例公式：水位随距离指数衰减，你可以替换成自己的地下水动力学公式
    h = h0 * np.exp(-K * x / L)
    return x, h

# 运行模拟
x, h = simulate_groundwater(K, h0, L, time_steps)

# 5. 绘制交互式图表（和你原来的 plotly 兼容）
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=x,
    y=h,
    mode='lines+markers',
    line=dict(color='#1f77b4', width=3),
    marker=dict(size=6, color='#ff7f0e'),
    name='模拟水位分布'
))

# 美化图表
fig.update_layout(
    title={
        'text': "地下水水位分布模拟结果",
        'y':0.9,
        'x':0.5,
        'xanchor': 'center',
        'yanchor': 'top'
    },
    xaxis_title="距离 (m)",
    yaxis_title="水位高度 (m)",
    template="plotly_white",
    height=600
)

# 显示图表
st.plotly_chart(fig, use_container_width=True)

# 6. 显示当前参数和结果统计
st.subheader("📊 当前参数与结果统计")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="渗透系数 K", value=f"{K} m/d")
with col2:
    st.metric(label="初始水位 h₀", value=f"{h0} m")
with col3:
    st.metric(label="最高水位", value=f"{np.max(h):.2f} m")
with col4:
    st.metric(label="最低水位", value=f"{np.min(h):.2f} m")

# 7. 数据下载功能（可选，方便后续分析）
st.download_button(
    label="📥 下载模拟数据为 CSV",
    data="距离(m),水位(m)\n" + "\n".join([f"{xi:.2f},{hi:.2f}" for xi, hi in zip(x, h)]),
    file_name="groundwater_simulation_data.csv",
    mime="text/csv"
)