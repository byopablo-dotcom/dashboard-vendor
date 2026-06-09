import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import re

st.set_page_config(page_title="Monitoring Vendor", page_icon="💰", layout="wide")

st.title("💰 Dashboard Monitoring Pembayaran Vendor")

# URL Google Sheet Anda
SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQuqg7vbOY6JE_kW1gxXMAan5RPzUP-ePrTNlfYjFb-8CW7G-I4b3HZjT7fFDgz0YOx48QxCACLjcrW/pub?gid=651494347&single=true&output=csv"

@st.cache_data
def load_data():
    df = pd.read_csv(SHEET_URL)
    return df

df = load_data()

# ========== NAMA KOLOM YANG SUDAH DISESUAIKAN ==========
KOLOM_VENDOR = "NAMA VENDOR"
KOLOM_NOMINAL = "NILAI INV"
KOLOM_STATUS = "SISA BELUM TERBAYAR"

# Fungsi bersihkan angka dari format Rp
def clean_rupiah(val):
    if pd.isna(val):
        return 0
    # Ubah ke string
    val_str = str(val)
    # Hapus semua karakter selain digit (0-9)
    cleaned = re.sub(r'[^0-9]', '', val_str)
    if cleaned == '':
        return 0
    return float(cleaned)

# Fungsi tentukan status
def get_status(row):
    status_val = str(row[KOLOM_STATUS]).upper().strip()
    if status_val == "LUNAS":
        return "Lunas"
    else:
        return "Belum Terbayar"

# Proses data
df['Nominal_Bersih'] = df[KOLOM_NOMINAL].apply(clean_rupiah)
df['Status_Kategori'] = df.apply(get_status, axis=1)

# Hitung metrik
total_invoice = df['Nominal_Bersih'].sum()
total_lunas = df[df['Status_Kategori'] == 'Lunas']['Nominal_Bersih'].sum()
total_belum = df[df['Status_Kategori'] == 'Belum Terbayar']['Nominal_Bersih'].sum()

# Tampilkan metrik
col1, col2, col3 = st.columns(3)
col1.metric("💰 Total Invoice", f"Rp {total_invoice:,.0f}")
col2.metric("✅ Lunas", f"Rp {total_lunas:,.0f}")
col3.metric("⏳ Belum Terbayar", f"Rp {total_belum:,.0f}")

st.markdown("---")

# Filter di sidebar
st.sidebar.header("🎯 Filter")
filter_status = st.sidebar.multiselect(
    "Status yang ditampilkan",
    options=['Lunas', 'Belum Terbayar'],
    default=['Belum Terbayar']
)

df_filter = df[df['Status_Kategori'].isin(filter_status)]

# Tabel tagihan perlu tindakan
st.subheader("📋 Daftar Tagihan Perlu Tindakan")

if not df_filter.empty:
    # Pilih kolom yang akan ditampilkan (tanpa format styling yang error)
    cols_to_show = [KOLOM_VENDOR, KOLOM_NOMINAL, KOLOM_STATUS, 'Status_Kategori']
    
    # Buat dataframe untuk ditampilkan
    df_display = df_filter[cols_to_show].copy()
    
    # Tampilkan tanpa styling (biarkan polos dulu)
    st.dataframe(df_display, use_container_width=True)
    
    # Tombol download
    csv = df_filter.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name="tagihan_belum_lunas.csv",
        mime="text/csv"
    )
else:
    st.success("✨ Semua tagihan sudah lunas!")

# ========== GRAFIK ==========
st.subheader("📊 Visualisasi")

if not df.empty:
    chart_data = df.groupby('Status_Kategori')['Nominal_Bersih'].sum().reset_index()
    fig = px.bar(
        chart_data, 
        x='Status_Kategori', 
        y='Nominal_Bersih',
        title='Total Tagihan per Status',
        color='Status_Kategori',
        color_discrete_map={'Lunas':'green', 'Belum Terbayar':'red'},
        text_auto=True
    )
    fig.update_traces(texttemplate='Rp %{y:,.0f}')
    st.plotly_chart(fig, use_container_width=True)

# ========== GRAFIK TOP VENDOR ==========
if not df_filter.empty:
    st.subheader("🏆 Top 10 Vendor dengan Tagihan Belum Lunas")
    top_vendor = df_filter.groupby(KOLOM_VENDOR)['Nominal_Bersih'].sum().sort_values(ascending=False).head(10)
    
    if not top_vendor.empty:
        fig2 = px.bar(
            x=top_vendor.values,
            y=top_vendor.index,
            orientation='h',
            title='Vendor dengan Tagihan Terbanyak',
            labels={'x': 'Total Tagihan (Rp)', 'y': 'Vendor'}
        )
        fig2.update_traces(texttemplate='Rp %{x:,.0f}')
        st.plotly_chart(fig2, use_container_width=True)

st.caption(f"🕒 Terakhir diperbarui: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")