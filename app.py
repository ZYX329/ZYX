import streamlit as st
import pandas as pd
import plotly.express as px

# 设置页面标题
st.title('企业数字化转型指数查询系统')

# 读取数据
@st.cache_data
def load_data():
    df = pd.read_excel('1999-2023数值化转型指数数据.xlsx')
    # 修复列名中的空格
    df.columns = ['股票代码', '企业名称', '年份', '人工智能词频数', '大数据词频数', '云计算词频数', '区块链词频数', '数字技术运用词频数', '技术维度', '应用维度', '词总', '数字化转型指数']
    # 确保股票代码为字符串类型，方便显示前导零
    df['股票代码'] = df['股票代码'].astype(str).str.zfill(6)
    return df

df = load_data()

# 侧边栏查询选项
st.sidebar.header('查询选项')

# 股票代码选择
stock_codes = sorted(df['股票代码'].unique())
selected_stock = st.sidebar.selectbox('选择股票代码', stock_codes)

# 年份选择
min_year = df['年份'].min()
max_year = df['年份'].max()
selected_year = st.sidebar.selectbox('选择年份', sorted(df['年份'].unique()), index=len(sorted(df['年份'].unique()))-1)

# 筛选数据：获取该股票的所有年份数据和选择年份的数据
stock_all_data = df[df['股票代码'] == selected_stock]  # 所有年份数据
selected_year_data = df[(df['股票代码'] == selected_stock) & (df['年份'] == selected_year)]  # 选择年份数据

# 获取企业名称
company_name = stock_all_data['企业名称'].iloc[0] if not stock_all_data.empty else '未找到'

# 主内容区域

# 数据统计信息
st.subheader('数据统计信息')
st.write(f'总数据量: {len(df)} 条记录')
st.write(f'股票数量: {len(df["股票代码"].unique())} 家企业')
st.write(f'时间范围: {min_year} 年 - {max_year} 年')

# 显示数据示例
if st.checkbox('显示数据示例'):
    st.write(df.sample(10))

# 数据概览
st.header('数据概览')
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label='总股票数', value=len(df['股票代码'].unique()))
with col2:
    st.metric(label='年份范围', value=f'{min_year} - {max_year}')
with col3:
    st.metric(label='数据总量', value=len(df))

st.header(f'{company_name} ({selected_stock}) 数字化转型指数')

# 数字化转型指数详情
st.subheader('数字化转型指数')
if not selected_year_data.empty:
    # 创建指标网格
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label='人工智能词频数', value=selected_year_data['人工智能词频数'].iloc[0])
    with col2:
        st.metric(label='大数据词频数', value=selected_year_data['大数据词频数'].iloc[0])
    with col3:
        st.metric(label='云计算词频数', value=selected_year_data['云计算词频数'].iloc[0])
    
    col4, col5, col6 = st.columns(3)
    with col4:
        st.metric(label='区块链词频数', value=selected_year_data['区块链词频数'].iloc[0])
    with col5:
        st.metric(label='数字技术运用词频数', value=selected_year_data['数字技术运用词频数'].iloc[0])
    with col6:
        st.metric(label='数字化转型指数', value=selected_year_data['数字化转型指数'].iloc[0], delta=None)

# 显示查询结果表格
if not stock_all_data.empty:
    # 显示选择年份的数据表格
    if not selected_year_data.empty:
        st.dataframe(selected_year_data[['年份', '数字化转型指数', '技术维度', '应用维度']], 
                    hide_index=True, 
                    column_config={
                        '年份': '年份',
                        '数字化转型指数': '数字化转型指数',
                        '技术维度': '技术维度',
                        '应用维度': '应用维度'
                    })
    else:
        st.warning(f'没有找到{selected_year}年的数据')
    
    # 创建趋势图：显示所有年份数据
    fig = px.line(stock_all_data, 
                 x='年份', 
                 y=['数字化转型指数', '技术维度', '应用维度'], 
                 title=f'{company_name} ({selected_stock}) 数字化转型指数趋势',
                 labels={'value': '指数值', 'variable': '指标类型'},
                 markers=True)
    
    # 为选择的年份添加重点标记（仅在数字化转型指数指标上添加一个标记）
    if not selected_year_data.empty:
        metric = '数字化转型指数'
        value = selected_year_data[metric].iloc[0]
        fig.add_scatter(
            x=[selected_year],
            y=[value],
            mode='markers',
            marker=dict(size=12, color='red', symbol='star'),
            name=f'{metric} ({selected_year})',
            showlegend=False
        )
    
    # 美化图表
    fig.update_layout(
        xaxis_title='年份',
        yaxis_title='指数值',
        legend_title='指标类型',
        hovermode='x unified'
    )
    
    # 显示图表
    st.plotly_chart(fig, use_container_width=True)
    
    # 显示原始数据表
    st.subheader('原始数据')
    st.dataframe(stock_all_data[[
        '股票代码', '年份', '企业名称', '人工智能词频数', '大数据词频数', 
        '云计算词频数', '区块链词频数', '数字技术运用词频数', '技术维度', 
        '应用维度', '词总', '数字化转型指数'
    ]], use_container_width=True)
else:
    st.warning('没有找到该股票的数据')