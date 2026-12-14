import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title='Retail Analytics', layout='wide')
st.title('Retail Sales Dashboard')
st.caption('Pakistan retail network | Synthetic classroom data | PKR')

# Read Excel from the same GitHub repository as app.py
@st.cache_data
def load_data():
    df = pd.read_excel(Path(__file__).parent / 'retail_sales.xlsx', sheet_name='Sales')
    df['Date'] = pd.to_datetime(df['Date'])
    df['Revenue'] = df['Units'] * df['Unit Price']
    df['Profit'] = df['Revenue'] - df['Units'] * df['Unit Cost']
    return df

df = load_data()
# Interactive filters
st.sidebar.header('Filters')
cities = st.sidebar.multiselect('City', sorted(df.City.unique()), default=sorted(df.City.unique()))
categories = st.sidebar.multiselect('Category', sorted(df.Category.unique()), default=sorted(df.Category.unique()))
dates = st.sidebar.date_input('Date range', [df.Date.min().date(), df.Date.max().date()])
if len(dates) != 2:
    st.info('Select both start and end dates.')
    st.stop()
f = df[df.City.isin(cities) & df.Category.isin(categories) & df.Date.dt.date.between(*dates)].copy()
if f.empty:
    st.warning('No transactions match the selected filters.')
    st.stop()

# Key performance indicators
revenue, profit = f.Revenue.sum(), f.Profit.sum()
a,b,c,d = st.columns(4)
a.metric('Revenue', f'PKR {revenue:,.0f}')
b.metric('Profit', f'PKR {profit:,.0f}')
c.metric('Orders', f'{f.Order_ID.nunique():,}')
d.metric('Profit margin', f'{100*profit/revenue:.1f}%')

# Monthly trend
monthly = f.groupby(f.Date.dt.to_period('M').astype(str))[['Revenue','Profit']].sum().reset_index().rename(columns={'Date':'Month'})
st.plotly_chart(px.line(monthly, x='Month', y=['Revenue','Profit'], markers=True, title='Monthly performance'), use_container_width=True)

# Regional and category comparisons
left,right = st.columns(2)
city = f.groupby('City', as_index=False).Revenue.sum().sort_values('Revenue', ascending=False)
left.plotly_chart(px.bar(city, x='City', y='Revenue', color='City', title='Revenue by city'), use_container_width=True)
cat = f.groupby('Category', as_index=False).Revenue.sum()
right.plotly_chart(px.pie(cat, names='Category', values='Revenue', hole=.45, title='Revenue share by category'), use_container_width=True)

# Product profitability and payment channels
left,right = st.columns(2)
product = f.groupby('Product', as_index=False).Profit.sum().sort_values('Profit')
left.plotly_chart(px.bar(product, x='Profit', y='Product', orientation='h', title='Profit by product'), use_container_width=True)
payment = f.groupby('Payment', as_index=False).Revenue.sum()
right.plotly_chart(px.bar(payment, x='Payment', y='Revenue', title='Revenue by payment method'), use_container_width=True)

st.subheader('Transaction details')
st.dataframe(f, use_container_width=True, hide_index=True)
st.download_button('Download filtered data', f.to_csv(index=False).encode('utf-8'), 'filtered_sales.csv', 'text/csv')
