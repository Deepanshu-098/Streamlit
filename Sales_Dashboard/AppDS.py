from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='Sales Analytics Dashboard', page_icon='📊', layout='wide')

@st.cache_data
def load_data():
    return pd.read_csv(Path(__file__).parent / 'sales.csv', parse_dates=['Date'])

df = load_data()
st.title('📊 Sales Analytics Dashboard')
st.caption('Explore retail sales, profitability and product performance | Synthetic sample data')
st.sidebar.header('Filter your data')
regions = st.sidebar.multiselect('Region', sorted(df['Region'].unique()), default=sorted(df['Region'].unique()))
categories = st.sidebar.multiselect('Category', sorted(df['Category'].unique()), default=sorted(df['Category'].unique()))
payments = st.sidebar.multiselect('Payment method', sorted(df['Payment Method'].unique()), default=sorted(df['Payment Method'].unique()))
start, end = df['Date'].min().date(), df['Date'].max().date()
dates = st.sidebar.date_input('Date range', (start, end), min_value=start, max_value=end)
if len(dates) != 2:
    st.info('Select both a start and an end date.')
    st.stop()
f = df[df['Region'].isin(regions) & df['Category'].isin(categories) & df['Payment Method'].isin(payments) & df['Date'].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))].copy()
if f.empty:
    st.warning('No transactions match your filters.')
    st.stop()
revenue = f['Sales'].sum()
profit = f['Profit'].sum()
a,b,c,d,e = st.columns(5)
a.metric('Total sales', f'₹{revenue:,.0f}')
b.metric('Total profit', f'₹{profit:,.0f}')
c.metric('Orders', f"{f['Order ID'].nunique():,}")
d.metric('Units sold', f"{f['Quantity'].sum():,}")
e.metric('Profit margin', f'{100*profit/revenue:.1f}%')
st.divider()
monthly = f.groupby(f['Date'].dt.to_period('M'))[['Sales','Profit']].sum().reset_index()
monthly['Date'] = monthly['Date'].dt.to_timestamp()
st.plotly_chart(px.line(monthly, x='Date', y=['Sales','Profit'], markers=True, title='Monthly sales and profit', labels={'value':'Amount (₹)','variable':'Metric'}), use_container_width=True)
a,b = st.columns(2)
with a:
    cat = f.groupby('Category', as_index=False)['Sales'].sum()
    st.plotly_chart(px.pie(cat, names='Category', values='Sales', hole=.45, title='Sales by category'), use_container_width=True)
with b:
    reg = f.groupby('Region', as_index=False)['Sales'].sum().sort_values('Sales', ascending=False)
    st.plotly_chart(px.bar(reg, x='Region', y='Sales', color='Region', title='Sales by region', labels={'Sales':'Sales (₹)'}), use_container_width=True)
a,b = st.columns(2)
with a:
    top = f.groupby('Product', as_index=False)['Sales'].sum().nlargest(10,'Sales').sort_values('Sales')
    st.plotly_chart(px.bar(top, x='Sales', y='Product', orientation='h', title='Top 10 products by revenue', labels={'Sales':'Sales (₹)'}), use_container_width=True)
with b:
    pay = f.groupby('Payment Method', as_index=False)['Order ID'].nunique().rename(columns={'Order ID':'Orders'})
    st.plotly_chart(px.bar(pay, x='Payment Method', y='Orders', color='Payment Method', title='Orders by payment method'), use_container_width=True)
st.subheader('Transaction details')
st.dataframe(f.sort_values('Date', ascending=False), hide_index=True, use_container_width=True)
st.download_button('Download filtered data', f.to_csv(index=False).encode('utf-8'), 'filtered_sales.csv', 'text/csv')
