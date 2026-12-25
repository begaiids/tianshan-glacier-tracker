import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="TianShan Glacier Tracker", layout="wide")

st.title("TianShan Glacier Tracker")
st.write(
    "Interactive monitor of glacier surface area loss across major mountain"
    " basins of Kyrgyzstan (Data sources: WGMS & CAIAG)."
)

raw_df = pd.read_excel("glaciersl.xlsx").dropna(subset=["Latitude", "Longitude"])

df = pd.DataFrame({
    "Name": raw_df.iloc[:, 0],
    "Region": raw_df.iloc[:, 1],
    "Latitude": pd.to_numeric(raw_df.iloc[:, 2], errors="coerce"),
    "Longitude": pd.to_numeric(raw_df.iloc[:, 3], errors="coerce"),
    "Baseline_Area": pd.to_numeric(raw_df.iloc[:, 4], errors="coerce"),
    "Latest_Area": pd.to_numeric(raw_df.iloc[:, 5], errors="coerce"),
    "Risk_Level": raw_df.iloc[:, 6].astype(str).str.strip(),
})

df["Loss_Pct"] = (
    (df["Latest_Area"] - df["Baseline_Area"]) / df["Baseline_Area"]
) * 100

selected_risk = st.selectbox(
    "Filter by Area Loss Severity:", ["All", "High", "Moderate", "Low"]
)

if selected_risk != "All":
  filtered_df = df[df["Risk_Level"] == selected_risk]
else:
  filtered_df = df

col1, col2, col3, col4 = st.columns(4)
total_base = filtered_df["Baseline_Area"].sum()
total_latest = filtered_df["Latest_Area"].sum()
net_loss = total_latest - total_base

col1.metric("Glaciers Monitored", f"{len(filtered_df)}")
col2.metric("Total Baseline Area", f"{total_base:.1f} km²")
col3.metric("Total Latest Area", f"{total_latest:.1f} km²")
col4.metric("Net Ice Area Loss", f"{net_loss:.1f} km²", delta_color="inverse")

st.divider()

st.subheader("Interactive Glacier Map of Kyrgyzstan")

color_map = {"High": "#ef4444", "Moderate": "#f59e0b", "Low": "#22c55e"}

fig_map = px.scatter_map(
    filtered_df,
    lat="Latitude",
    lon="Longitude",
    color="Risk_Level",
    color_discrete_map=color_map,
    size="Baseline_Area",
    size_max=28,
    zoom=6.2,
    center={"lat": 41.4, "lon": 76.2},
    hover_name="Name",
    hover_data={
        "Region": True,
        "Baseline_Area": ":.1f",
        "Latest_Area": ":.2f",
        "Loss_Pct": ":.2f",
        "Risk_Level": True,
        "Latitude": False,
        "Longitude": False,
    },
    map_style="open-street-map",
    height=480,
)
fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
st.plotly_chart(fig_map, use_container_width=True)

left_col, right_col = st.columns([1.1, 1])

with left_col:
  st.subheader("Area Comparison: Baseline vs. Latest (km²)")
  fig_bar = px.bar(
      filtered_df,
      x="Name",
      y=["Baseline_Area", "Latest_Area"],
      barmode="group",
      labels={"value": "Area (km²)", "Name": "Glacier", "variable": "Period"},
      color_discrete_sequence=["#38bdf8", "#0284c7"],
  )
  st.plotly_chart(fig_bar, use_container_width=True)

with right_col:
  st.subheader("Verified Glacier Dataset")
  st.dataframe(filtered_df, use_container_width=True, height=400)

st.caption(
    "Data compiled from WGMS, CAIAG, SilkAdv, Wikipedia & regional"
    " glaciological records | Built with Python, Pandas, Streamlit & Plotly"
)

