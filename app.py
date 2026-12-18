import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Konfigurasi Halaman
st.set_page_config(
    page_title="Dashboard Risiko Supply Chain",
    page_icon="🚚",
    layout="wide"
)

# 2. Load Data (menggunakan cache agar dashboard cepat)
@st.cache_data
def load_data():
    # Sesuaikan nama file jika menggunakan file penuh
    df = pd.read_csv("data_clean_v1_catatan_unik.csv")
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("File 'data_clean_v1_catatan_unik.csv' tidak ditemukan. Pastikan file berada di folder yang sama dengan app.py.")
    st.stop()

# 3. Judul Dashboard
st.title("🚚 Dashboard Analisis Risiko & Logistik Supply Chain")
st.markdown("Eksplorasi interaktif berdasarkan data catatan unik hasil *data cleaning*.")

# 4. Sidebar Filter
st.sidebar.header("Filter Data")

# Filter Kelas Risiko
risk_options = df["risk_classification"].unique().tolist()
selected_risk = st.sidebar.multiselect(
    "Pilih Kelas Risiko:",
    options=risk_options,
    default=risk_options
)

# Filter Negara (jika kolom tersedia di dataset unik)
if "supplier_country" in df.columns:
    country_options = sorted(df["supplier_country"].unique().tolist())
    selected_country = st.sidebar.multiselect(
        "Pilih Negara Pemasok:",
        options=country_options,
        default=country_options[:10] # Default 10 negara pertama agar ringan
    )
    filtered_df = df[
        (df["risk_classification"].isin(selected_risk)) &
        (df["supplier_country"].isin(selected_country))
    ]
else:
    filtered_df = df[df["risk_classification"].isin(selected_risk)]

# 5. KPI Metrics (Baris Atas)
st.subheader("Ringkasan Metrik Utama")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Catatan", f"{len(filtered_df):,}")

with col2:
    high_risk_pct = (
        (filtered_df["risk_classification"] == "High Risk").mean() * 100
        if len(filtered_df) > 0 else 0
    )
    st.metric("Proporsi High Risk", f"{high_risk_pct:.1f}%")

with col3:
    avg_dev = filtered_df["delivery_time_deviation"].mean() if len(filtered_df) > 0 else 0
    st.metric("Rata-rata Deviasi Waktu", f"{avg_dev:.2f}")

with col4:
    avg_delay = filtered_df["delay_probability"].mean() if len(filtered_df) > 0 else 0
    st.metric("Rata-rata Probabilitas Delay", f"{avg_delay:.3f}")

st.divider()

# 6. Visualisasi Grafik (2 Kolom)
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Sebaran Kelas Risiko")
    risk_counts = filtered_df["risk_classification"].value_counts().reset_index()
    risk_counts.columns = ["Kelas Risiko", "Jumlah"]
    
    fig_risk = px.bar(
        risk_counts,
        x="Kelas Risiko",
        y="Jumlah",
        color="Kelas Risiko",
        color_discrete_map={
            "High Risk": "#EF4444",
            "Moderate Risk": "#F59E0B",
            "Low Risk": "#10B981"
        },
        text_auto=True
    )
    st.plotly_chart(fig_risk, use_container_width=True)

with col_right:
    st.subheader("Distribusi Deviasi Waktu Pengiriman")
    fig_dev = px.histogram(
        filtered_df,
        x="delivery_time_deviation",
        nbins=40,
        color_discrete_sequence=["#3B82F6"],
        opacity=0.8
    )
    # Garis batas merah di angka 0
    fig_dev.add_vline(x=0, line_dash="dash", line_color="red", annotation_text="Tepat Waktu (0)")
    st.plotly_chart(fig_dev, use_container_width=True)

# 7. Baris Bawah: Perbandingan Korelasi / Hubungan Variabel
st.subheader("Hubungan Disruption Likelihood Score vs Delay Probability")
sample_df = filtered_df.sample(min(2000, len(filtered_df))) if len(filtered_df) > 0 else filtered_df

fig_scatter = px.scatter(
    sample_df,
    x="disruption_likelihood_score",
    y="delay_probability",
    color="risk_classification",
    color_discrete_map={
        "High Risk": "#EF4444",
        "Moderate Risk": "#F59E0B",
        "Low Risk": "#10B981"
    },
    opacity=0.6,
    title="Sampel hingga 2.000 data (perhatikan batas tegas 0.3 dan 0.7 pada sumbu X)"
)
st.plotly_chart(fig_scatter, use_container_width=True)

# 8. Tabel Data Interaktif
with st.expander("Lihat Tabel Data Mentah (Top 100 Baris)"):
    st.dataframe(filtered_df.head(100), use_container_width=True)
