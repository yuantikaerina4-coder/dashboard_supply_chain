import pandas as pd
import plotly.express as px
import streamlit as st

# 1. Konfigurasi Halaman
st.set_page_config(
    page_title="Dashboard Analisis Risiko & Logistik Supply Chain",
    page_icon="📦",
    layout="wide",
)


# 2. Fungsi Pop-up Modal Error
@st.dialog("⚠️ Peringatan Filter Kosong")
def popup_error_filter():
  st.write("Semua pilihan **Kelas Risiko** saat ini kosong.")
  st.write(
      "Silakan pilih kembali minimal satu kategori pada panel **sidebar** di"
      " sebelah kiri agar grafik dapat ditampilkan."
  )
  if st.button("Saya Mengerti", type="primary"):
    st.rerun()


# 3. Fungsi Memuat Data dengan Validasi Error
@st.cache_data
def load_data():
  return pd.read_csv("data_clean_v1_catatan_unik.csv")


try:
  df = load_data()
except FileNotFoundError:
  st.toast("File dataset tidak ditemukan!", icon="❌")
  st.error(
      "❌ **Gagal Memuat Data:** File `data_clean_v1_catatan_unik.csv` tidak"
      " ditemukan. Pastikan file berada di folder atau repository yang sama"
      " dengan `app.py`."
  )
  st.stop()
except Exception as e:
  st.toast("Terjadi kesalahan saat membaca file!", icon="⚠️")
  st.error(f"⚠️ **Error Sistem:** Terjadi kesalahan tak terduga: {e}")
  st.stop()

# 4. Judul Dashboard
st.title("📦 Dashboard Analisis Risiko & Logistik Supply Chain")
st.markdown(
    "Eksplorasi interaktif berdasarkan data catatan unik hasil *data cleaning*."
)

# 5. Sidebar Filter
st.sidebar.header("Filter Data")

risk_options = (
    sorted(df["risk_classification"].dropna().unique().tolist())
    if "risk_classification" in df.columns
    else []
)
selected_risks = st.sidebar.multiselect(
    "Pilih Kelas Risiko:", options=risk_options, default=risk_options
)

# Terapkan filter
if "risk_classification" in df.columns:
  filtered_df = df[df["risk_classification"].isin(selected_risks)]
else:
  filtered_df = df.copy()

# Validasi jika hasil filter kosong (Input Gagal)
if filtered_df.empty:
  st.toast("Tidak ada data yang sesuai dengan filter!", icon="🚨")
  popup_error_filter()
  st.warning(
      "**Data Kosong!** Tidak ada data yang cocok dengan filter yang dipilih. "
      "Silakan pilih minimal satu **Kelas Risiko** pada *sidebar* di sebelah"
      " kiri."
  )
  st.stop()

# 6. Baris Atas: Kartu KPI Ringkasan
col1, col2, col3, col4 = st.columns(4)

total_records = len(filtered_df)
high_risk_count = (
    (filtered_df["risk_classification"] == "High Risk").sum()
    if "risk_classification" in filtered_df.columns
    else 0
)
high_risk_pct = (
    (high_risk_count / total_records * 100) if total_records > 0 else 0.0
)

col1.metric("Total Catatan", f"{total_records:,}")
col2.metric("Jumlah High Risk", f"{high_risk_count:,}")
col3.metric("Proporsi High Risk", f"{high_risk_pct:.1f}%")

if "delay_probability" in filtered_df.columns:
  avg_delay = filtered_df["delay_probability"].mean()
  col4.metric("Rata-rata Delay Probability", f"{avg_delay:.2f}")
else:
  col4.metric("Status Data", "Aktif")

st.divider()

# 7. Baris Tengah: Distribusi Risiko & Deviasi Waktu
col_left, col_right = st.columns(2)

color_map = {
    "High Risk": "#EF4444",
    "Moderate Risk": "#F59E0B",
    "Low Risk": "#10B981",
}

with col_left:
  st.subheader("Distribusi Kelas Risiko")
  if "risk_classification" in filtered_df.columns:
    risk_counts = (
        filtered_df["risk_classification"].value_counts().reset_index()
    )
    risk_counts.columns = ["risk_classification", "count"]
    fig_risk = px.bar(
        risk_counts,
        x="risk_classification",
        y="count",
        color="risk_classification",
        color_discrete_map=color_map,
        labels={"risk_classification": "Kelas Risiko", "count": "Jumlah Data"},
    )
    st.plotly_chart(fig_risk, use_container_width=True)
  else:
    st.info("Kolom `risk_classification` tidak ditemukan dalam dataset.")

with col_right:
  st.subheader("Distribusi Deviasi Waktu Pengiriman")
  if "delivery_time_deviation" in filtered_df.columns:
    fig_dev = px.histogram(
        filtered_df,
        x="delivery_time_deviation",
        nbins=30,
        labels={
            "delivery_time_deviation": "Deviasi Waktu",
            "count": "Frekuensi",
        },
    )
    fig_dev.add_vline(
        x=0, line_dash="dash", line_color="red", annotation_text="Tepat Waktu"
    )
    st.plotly_chart(fig_dev, use_container_width=True)
  else:
    st.info("Kolom `delivery_time_deviation` tidak ditemukan dalam dataset.")

# 8. Baris Bawah: Perbandingan Korelasi / Hubungan Variabel
st.subheader("Hubungan Disruption Likelihood Score vs Delay Probability")
if (
    "disruption_likelihood_score" in filtered_df.columns
    and "delay_probability" in filtered_df.columns
):
  sample_df = filtered_df.sample(min(2000, len(filtered_df)), random_state=42)
  fig_scatter = px.scatter(
      sample_df,
      x="disruption_likelihood_score",
      y="delay_probability",
      color=(
          "risk_classification"
          if "risk_classification" in sample_df.columns
          else None
      ),
      color_discrete_map=color_map,
      labels={
          "disruption_likelihood_score": "Disruption Likelihood Score",
          "delay_probability": "Delay Probability",
          "risk_classification": "Kelas Risiko",
      },
      opacity=0.7,
  )
  st.plotly_chart(fig_scatter, use_container_width=True)
else:
  st.info(
      "Kolom `disruption_likelihood_score` atau `delay_probability` tidak"
      " ditemukan."
  )

# 9. Pratinjau Data
with st.expander("Lihat Tabel Data (100 Baris Pertama)"):
  st.dataframe(filtered_df.head(100), use_container_width=True)

