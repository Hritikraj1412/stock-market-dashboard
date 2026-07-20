import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# setup the page layout first
st.set_page_config(page_title="Stock Tracker", page_icon="📈", layout="wide")

st.title("📈 Live Stock Market Dashboard")
st.write("A simple dashboard to track stock prices and view interactive charts.")

# --- Sidebar settings ---
st.sidebar.header("Settings")

# get user input, default to Apple
ticker = st.sidebar.text_input("Stock Ticker:", value="AAPL").upper()

timeframe = st.sidebar.selectbox(
    "Time Period:",
    ["1d", "5d", "1mo", "6mo", "1y", "5y", "max"],
    index=4 # default to 1 year
)

chart_type = st.sidebar.radio("Chart Type:", ["Line", "Candlestick"])

# caching this so we don't spam the yahoo finance api and get blocked
@st.cache_data(ttl=300) 
def get_stock_data(t, p):
    s = yf.Ticker(t)
    return s.history(period=p), s.info

try:
    df, info = get_stock_data(ticker, timeframe)
    
    # print(df.head()) # uncomment to debug data fetch

    if df.empty:
        st.error(f"Couldn't find any data for '{ticker}'. Did you type the symbol correctly?")
    else:
        name = info.get('longName', ticker)
        st.subheader(f"{name} ({ticker})")

        # calculate the current price and change
        current_price = df['Close'].iloc[-1]
        
        # fallback just in case there's only 1 day of data available
        prev_price = df['Close'].iloc[-2] if len(df) > 1 else current_price
        
        diff = current_price - prev_price
        pct_change = (diff / prev_price) * 100

        # show the top stat cards
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Current Price", f"${current_price:.2f}", f"{diff:+.2f} ({pct_change:+.2f}%)")
        col2.metric("Day High", f"${df['High'].iloc[-1]:.2f}")
        col3.metric("Day Low", f"${df['Low'].iloc[-1]:.2f}")
        col4.metric("Volume", f"{int(df['Volume'].iloc[-1]):,}")

        st.write("---") 

        # draw the main chart
        st.subheader(f"Price Chart - {timeframe.upper()}")
        fig = go.Figure()

        if chart_type == "Line":
            fig.add_trace(go.Scatter(
                x=df.index, y=df['Close'], 
                mode='lines', name='Close', line=dict(color='#00CC96')
            ))
        else:
            fig.add_trace(go.Candlestick(
                x=df.index, open=df['Open'], high=df['High'],
                low=df['Low'], close=df['Close'], name='Candles'
            ))

        # make the chart look nice and dark
        fig.update_layout(
            xaxis_title="Date", yaxis_title="Price (USD)",
            height=500, template="plotly_dark",
            margin=dict(l=10, r=10, t=20, b=10) 
        )
        
        st.plotly_chart(fig, use_container_width=True)

        # TODO: maybe add moving averages to the chart later 

        # raw data toggle for nerds
        with st.expander("Show raw data table"):
            st.dataframe(df.sort_index(ascending=False), use_container_width=True)

except Exception as e:
    # print(e)
    st.error("Something went wrong while loading the data. The API might be down.")