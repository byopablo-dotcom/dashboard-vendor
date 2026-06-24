import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import re
from PIL import Image
import requests
from io import BytesIO

st.set_page_config(page_title="Monitoring Vendor", page_icon="💰", layout="wide")

# ========== LOGO DI POJOK KANAN ATAS ==========
LOGO_URL = "https://i.ibb.co.com/jvMsmG76/logo-blii.png"

col_title, col_logo = st.columns([10, 1])
with col_title:
    st.title("💰 MONITORING PEMBAYARAN VENDOR")
with col_logo:
    try:
        response = requests.get(LOGO_URL)
        logo = Image.open(BytesIO(response.content))
        st.image(logo, width=180)
    except:
        st.image("https://via.placeholder.com/180x180?text=Logo", width=180)

# URL Google Sheet
SHEET_URL = "https://docs.google.com/spreadsheets/d/1u6GjCRIb-m42zoZtRn24O0uJhT0f_f6QL9YQfkWOjts/export?format=csv&gid=345129766"

@st.cache_data(ttl=0)
def load_data():
    df = pd.read_csv(SHEET_URL, skiprows=2)
    kolom_A_sampai_P = df.iloc[:, 0:16]
    df = df.dropna(how='all', subset=kolom_A_sampai_P.columns)
    return df

# ========== SIDEBAR ==========
st.sidebar.header("🔄 Refresh Data")
if st.sidebar.button("🔄 Refresh Data Sekarang"):
    st.cache_data.clear()
    st.rerun()
st.sidebar.markdown("---")

df = load_data()

# ========== AMBIL KOLOM ==========
kolom_yang_diambil = [0, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15]
df = df.iloc[:, kolom_yang_diambil]

df.columns = [
    "No IO",
    "Pelanggan",
    "Nama Project",
    "Deskripsi Pekerjaan",
    "Segment ",
    "Nilai Invoice",
    "Pembayaran di",
    "Diterima Kantor Pusat/Kanwil",  # ← KOLOM L (index 7)
    "Total Pembayaran",
    "Sisa Terbayar",
    "Keterangan Posisi",
    "TOP Internal"
]

# ========== FUNGSI ==========
def clean_rupiah(val):
    if pd.isna(val):
        return 0
    cleaned = re.sub(r'[^0-9]', '', str(val))
    return float(cleaned) if cleaned else 0

def get_status(row):
    status_val = str(row["Sisa Terbayar"]).upper().strip()
    if status_val == "LUNAS":
        return "Lunas"
    else:
        return "Belum Terbayar"

df['Nilai_Invoice_Bersih'] = df["Nilai Invoice"].apply(clean_rupiah)
df['Keterangan'] = df.apply(get_status, axis=1)

# ========== FILTER ==========
st.sidebar.header("🎯 Filter Data")

all_customers = df["Pelanggan"].dropna().unique()
filter_customer = st.sidebar.multiselect("Nama Customer", options=all_customers, default=[])

filter_status = st.sidebar.selectbox("Status Pembayaran", options=["Semua", "Lunas", "Belum Terbayar"], index=2)

# ========== FILTER URUTAN TANGGAL (BERDASARKAN KOLOM DITERIMA KANTOR PUSAT/KANWIL) ==========
st.sidebar.subheader("📅 Urutan Tanggal")
sort_tanggal = st.sidebar.radio(
    "Urutan berdasarkan Diterima Kantor Pusat/Kanwil:",
    options=["Terbaru ke Terlama", "Terlama ke Terbaru"],
    index=0
)

# ========== TERAPKAN FILTER ==========
df_filter = df.copy()

if filter_customer:
    df_filter = df_filter[df_filter["Pelanggan"].isin(filter_customer)]

if filter_status == "Lunas":
    df_filter = df_filter[df_filter['Keterangan'] == "Lunas"]
elif filter_status == "Belum Terbayar":
    df_filter = df_filter[df_filter['Keterangan'] == "Belum Terbayar"]

# ========== URUTKAN BERDASARKAN KOLOM "Diterima Kantor Pusat/Kanwil" ==========
if "Diterima Kantor Pusat/Kanwil" in df_filter.columns:
    # Konversi ke datetime
    df_filter["Tanggal_Parse"] = pd.to_datetime(df_filter["Diterima Kantor Pusat/Kanwil"], errors='coerce')
    
    # Urutkan
    if sort_tanggal == "Terbaru ke Terlama":
        df_filter = df_filter.sort_values(by="Tanggal_Parse", ascending=False)
    else:  # Terlama ke Terbaru
        df_filter = df_filter.sort_values(by="Tanggal_Parse", ascending=True)

# ========== METRIK ==========
total_nilai = df_filter['Nilai_Invoice_Bersih'].sum()
total_jumlah = len(df_filter)
lunas_df = df_filter[df_filter['Keterangan'] == "Lunas"]
lunas_nilai = lunas_df['Nilai_Invoice_Bersih'].sum()
lunas_jumlah = len(lunas_df)
belum_df = df_filter[df_filter['Keterangan'] == "Belum Terbayar"]
belum_nilai = belum_df['Nilai_Invoice_Bersih'].sum()
belum_jumlah = len(belum_df)

# ========== CSS CARD WARNA LOGO ==========
st.markdown("""
<style>
.card-total {
    background: linear-gradient(135deg, #0033a0 0%, #1a5bbf 50%, #4a8ce0 100%);
    padding: 20px;
    border-radius: 12px;
    color: white;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    margin: 10px 0;
}
.card-lunas {
    background: linear-gradient(135deg, #e87a00 0%, #f5a623 50%, #f7c948 100%);
    padding: 20px;
    border-radius: 12px;
    color: white;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    margin: 10px 0;
}
.card-belum {
    background: linear-gradient(135deg, #c0392b 0%, #e74c3c 50%, #f1948a 100%);
    padding: 20px;
    border-radius: 12px;
    color: white;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    margin: 10px 0;
}
.card-label {
    font-size: 14px;
    opacity: 0.9;
    font-weight: 500;
}
.card-value {
    font-size: 28px;
    font-weight: bold;
    margin: 8px 0;
}
.card-sub {
    font-size: 14px;
    opacity: 0.85;
}
</style>
""", unsafe_allow_html=True)

# ========== 3 CARD BERWARNA ==========
st.subheader("📊 Ringkasan")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="card-total">
        <div class="card-label">💰 TOTAL INVOICE</div>
        <div class="card-value">Rp {total_nilai:,.0f}</div>
        <div class="card-sub">📄 Jumlah: {total_jumlah:,} invoice</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="card-lunas">
        <div class="card-label">✅ TOTAL LUNAS</div>
        <div class="card-value">Rp {lunas_nilai:,.0f}</div>
        <div class="card-sub">📄 Jumlah: {lunas_jumlah:,} invoice</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="card-belum">
        <div class="card-label">⏳ TOTAL BELUM BAYAR</div>
        <div class="card-value">Rp {belum_nilai:,.0f}</div>
        <div class="card-sub">📄 Jumlah: {belum_jumlah:,} invoice</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ========== DAFTAR TAGIHAN ==========
st.subheader("📋 Daftar Tagihan")
kolom_tampil = [
    "No IO",
    "Pelanggan",
    "Nama Project",
    "Deskripsi Pekerjaan",
    "Segment ",
    "Nilai Invoice",
    "Pembayaran di",
    "Diterima Kantor Pusat/Kanwil",
    "Total Pembayaran",
    "Sisa Terbayar",
    "Keterangan Posisi",
    "TOP Internal"
]
st.dataframe(df_filter[kolom_tampil], use_container_width=True)

csv = df_filter[kolom_tampil].to_csv(index=False).encode('utf-8')
st.download_button("📥 Download CSV", csv, "data_tagihan.csv", "text/csv")

# ========== GRAFIK ==========
st.subheader("📊 Visualisasi")
if not df_filter.empty:
    chart_nilai = df_filter.groupby('Keterangan')['Nilai_Invoice_Bersih'].sum().reset_index()
    fig_nilai = px.bar(chart_nilai, x='Keterangan', y='Nilai_Invoice_Bersih',
                       title='Total Nilai Tagihan per Status',
                       color='Keterangan',
                       color_discrete_map={'Lunas':'green', 'Belum Terbayar':'red'},
                       text_auto=True)
    fig_nilai.update_traces(texttemplate='Rp %{y:,.0f}')
    st.plotly_chart(fig_nilai, use_container_width=True)

st.caption(f"🕒 Terakhir diperbarui: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
st.info("🔄 Klik tombol 'Refresh Data Sekarang' di sidebar untuk mengambil data terbaru dari Google Sheet")