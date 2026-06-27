import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# KONFIGURASI DASHBOARD
# ============================================================
st.set_page_config(
    page_title="PT Andalas Manufaktur — Dashboard",
    page_icon="🏭",
    layout="wide"
)

# ============================================================
# LOAD DATA
# ============================================================
df = pd.read_csv('data_produksi_bersih.csv')
df_maint = pd.read_csv('data_maintenance_bersih.csv')
df['tanggal'] = pd.to_datetime(df['tanggal'])
df_maint['tanggal'] = pd.to_datetime(df_maint['tanggal'])

# ============================================================
# HEADER
# ============================================================
st.title("🏭 PT Andalas Manufaktur")
st.subheader("Executive Dashboard — Operation Excellence 2026")
st.markdown("---")

# ============================================================
# METRIK UTAMA (KPI Cards)
# ============================================================
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Produksi (OK)", f"{df['output_ok'].sum():,} unit")
with col2:
    st.metric("Total Reject (NG)", f"{df['reject_ng'].sum():,} unit")
with col3:
    st.metric("Rata-rata Reject Rate", f"{df['reject_rate_pct'].mean():.2f}%")
with col4:
    st.metric("Total Downtime", f"{df_maint['durasi_downtime_jam'].sum():.1f} jam")

st.markdown("---")

# ============================================================
# BARIS 1: Reject per Shift & Downtime per Mesin
# ============================================================
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Reject Rate per Shift")
    reject_shift = df.groupby('grup_shift')['reject_rate_pct'].mean().reset_index()
    fig1 = px.bar(
        reject_shift, x='grup_shift', y='reject_rate_pct',
        color='grup_shift',
        color_discrete_map={'A':'steelblue','B':'tomato','C':'mediumseagreen'},
        labels={'grup_shift':'Shift','reject_rate_pct':'Reject Rate (%)'},
        text_auto='.2f'
    )
    fig1.update_layout(showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("⏱️ Total Downtime per Mesin")
    downtime = df_maint.groupby('nama_mesin')['durasi_downtime_jam'].sum().reset_index()
    downtime = downtime.sort_values('durasi_downtime_jam', ascending=False)
    fig2 = px.bar(
        downtime, x='nama_mesin', y='durasi_downtime_jam',
        color='durasi_downtime_jam',
        color_continuous_scale='Reds',
        labels={'nama_mesin':'Mesin','durasi_downtime_jam':'Downtime (Jam)'},
        text_auto='.1f'
    )
    fig2.update_layout(showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig2, use_container_width=True)

# ============================================================
# BARIS 2: Reject per Skill Level & Biaya Maintenance
# ============================================================
col3, col4 = st.columns(2)

with col3:
    st.subheader("👷 Reject Rate per Skill Level")
    reject_skill = df.groupby('skill_level')['reject_rate_pct'].mean().reset_index()
    fig3 = px.bar(
        reject_skill, x='skill_level', y='reject_rate_pct',
        color='reject_rate_pct',
        color_continuous_scale='RdYlGn_r',
        labels={'skill_level':'Skill Level','reject_rate_pct':'Reject Rate (%)'},
        text_auto='.2f'
    )
    fig3.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("💰 Biaya Maintenance per Mesin")
    biaya = df_maint.groupby('nama_mesin')['biaya_perbaikan'].sum().reset_index()
    biaya = biaya.sort_values('biaya_perbaikan', ascending=False)
    fig4 = px.bar(
        biaya, x='nama_mesin', y='biaya_perbaikan',
        color='biaya_perbaikan',
        color_continuous_scale='Blues',
        labels={'nama_mesin':'Mesin','biaya_perbaikan':'Total Biaya (Rp)'},
        text_auto='.2s'
    )
    fig4.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig4, use_container_width=True)

# ============================================================
# BARIS 3: Tren Reject per Bulan (Full Width)
# ============================================================
st.markdown("---")
st.subheader("📈 Tren Reject Rate per Bulan")
tren = df.groupby(df['tanggal'].dt.to_period('M').astype(str))['reject_rate_pct'].mean().reset_index()
tren.columns = ['Bulan', 'Reject Rate (%)']
fig5 = px.line(
    tren, x='Bulan', y='Reject Rate (%)',
    markers=True, line_shape='spline',
    color_discrete_sequence=['tomato']
)
fig5.update_traces(line_width=3, marker_size=8)
st.plotly_chart(fig5, use_container_width=True)

# ============================================================
# BARIS 4: Filter Interaktif
# ============================================================
st.markdown("---")
st.subheader("🔍 Eksplorasi Data Interaktif")

shift_filter = st.selectbox("Pilih Shift:", ['Semua', 'A', 'B', 'C'])

if shift_filter != 'Semua':
    df_filter = df[df['grup_shift'] == shift_filter]
else:
    df_filter = df.copy()

fig6 = px.scatter(
    df_filter, x='setting_speed', y='reject_rate_pct',
    color='nama_mesin', size='output_ok',
    hover_data=['nama_operator', 'skill_level'],
    labels={'setting_speed':'Speed (RPM)', 'reject_rate_pct':'Reject Rate (%)'},
    title=f'Hubungan Speed vs Reject Rate — Shift {shift_filter}'
)
st.plotly_chart(fig6, use_container_width=True)

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.caption("📊 PT Andalas Manufaktur | Operation Excellence 2026 | Data Analitik")