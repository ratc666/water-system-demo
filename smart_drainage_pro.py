import streamlit as st
import numpy as np
import plotly.graph_objects as go

# 页面配置
st.set_page_config(
    page_title="城市暴雨内涝模拟系统",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 标题与说明
st.title("🌊 城市暴雨内涝模拟与智慧排水演示系统")
st.markdown("本系统结合《地下水运动方程》物理机理与人工智能预警逻辑，展示智慧排水对城市安全的影响。")

# 侧边栏参数设置
with st.sidebar:
    st.header("参数设置")
    rain_intensity = st.slider("暴雨强度 (mm/h)", 10, 100, 50, key="rain")
    pump_capacity = st.slider("传统泵站排水能力", 5, 50, 20, key="pump")
    enable_ai = st.checkbox("开启 AI 智慧预抽升", value=True)

# 模拟数据生成
time = np.arange(0, 50, 1)
# 单峰降雨曲线（模拟暴雨过程）
rainfall = rain_intensity * np.exp(-((time - 25)/12)**2)

# 传统系统水位模拟（反应式排水）
traditional_level = np.zeros_like(time, dtype=float)
for i in range(1, len(time)):
    inflow = rainfall[i] * 0.1  # 降雨转化为水量
    outflow = pump_capacity * 0.1 if traditional_level[i-1] > 5 else 0
    traditional_level[i] = max(0, traditional_level[i-1] + inflow - outflow)

# 智慧系统水位模拟（AI预抽升）
smart_level = np.zeros_like(time, dtype=float)
for i in range(1, len(time)):
    inflow = rainfall[i] * 0.1
    # AI预抽升逻辑：提前预判峰值，提前排水
    if enable_ai:
        predicted_peak = np.argmax(rainfall[i:i+10]) + i
        if predicted_peak > i:
            outflow = (pump_capacity + 15) * 0.1  # 预抽阶段加大排水
        else:
            outflow = pump_capacity * 0.1
    else:
        outflow = pump_capacity * 0.1 if smart_level[i-1] > 5 else 0
    smart_level[i] = max(0, smart_level[i-1] + inflow - outflow)

# 绘图
st.subheader("积水水位实时模拟对比")
fig = go.Figure()

# 降雨量（灰色区域）
fig.add_trace(go.Scatter(
    x=time, y=rainfall, name="实时降雨量",
    fill='tozeroy', line=dict(color='#888888', width=0),
    fillcolor='rgba(136, 136, 136, 0.5)'
))

# 传统系统水位（红色虚线）
fig.add_trace(go.Scatter(
    x=time, y=traditional_level, name="传统系统积水水位",
    line=dict(color='#ff4444', width=2, dash='dash')
))

# 智慧系统水位（绿色实线）
fig.add_trace(go.Scatter(
    x=time, y=smart_level, name="智慧系统积水水位",
    line=dict(color='#22cc66', width=2)
))

fig.update_layout(
    xaxis_title="时间(分钟)",
    yaxis_title="水位/流量高度",
    template="plotly_dark",
    height=400,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

st.plotly_chart(fig, use_container_width=True)

# 对比说明
col1, col2 = st.columns(2)
with col1:
    st.markdown("""
    <div style="background-color: #1a3a5a; padding: 20px; border-radius: 10px;">
    <h3 style="color: #44aaff;">传统系统痛点</h3>
    <ul style="color: #cceeff;">
    <li>监测滞后，反应不及时</li>
    <li>泵站运行效率低</li>
    <li>容易形成城市内涝</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="background-color: #1a4a2a; padding: 20px; border-radius: 10px;">
    <h3 style="color: #44dd88;">智慧系统优势</h3>
    <ul style="color: #ccffdd;">
    <li>AI 实时分析雨情</li>
    <li>自动调节流量、控制泵站</li>
    <li>提前预警，实现'预抽升'</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
