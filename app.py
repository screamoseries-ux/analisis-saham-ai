import streamlit as st
import yfinance as yf
import google.generativeai as genai

# Mengambil API Key secara aman dari pengaturan Streamlit Secrets
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-3.5-flash-lite"
)
hide_streamlit_style = """
<style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stToolbar"] {display: none !important;}
    [data-testid="stDecoration"] {display: none !important;}
    [data-testid="stStatusWidget"] {display: none !important;}
    .viewerBadge_container__r5tak {display: none !important;}
    .viewerBadge_link__qRIco {display: none !important;}
</style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

st.set_page_config(page_title="Analis Saham AI", page_icon="📈")
st.title("📈 Analis Laporan Keuangan AI")
st.caption("Ketik kode saham IDX (contoh: JPFA, BBRI, CPIN) untuk analisa otomatis.")

kode = st.text_input("Kode Saham (tanpa .JK):").strip().upper()

if st.button("Cari Data & Analisa", type="primary") and kode:
    with st.spinner(f"Menarik data keuangan {kode}..."):
        try:
            saham = yf.Ticker(f"{kode}.JK")
            info = saham.info
            laba_rugi = saham.financials.iloc[:, :3].to_string()
            neraca = saham.balance_sheet.iloc[:, :3].to_string()

            if not info or "longName" not in info:
                st.error("Kode saham tidak ditemukan di Bursa Efek Indonesia.")
            else:
                st.subheader(f"{info.get('longName')} ({kode}.JK)")
                col1, col2 = st.columns(2)
                col1.metric("Harga Terakhir", f"Rp {info.get('currentPrice', '-')}")
                col2.metric("PER (Trailing)", f"{round(info.get('trailingPE', 0), 2)}x")

                prompt = f"""
                Anda adalah analis pasar modal Indonesia. Analisa saham {kode} ({info.get('longName')}) berdasarkan data berikut:
                Info & Rasio: {info}
                Laporan Laba Rugi (3 Tahun Terakhir): {laba_rugi}
                Neraca Keuangan: {neraca}

                Sajikan dalam bahasa Indonesia yang ringkas, terstruktur, dan mudah dipahami:
                1. Ringkasan Kinerja Pendapatan & Laba Bersih
                2. Kesehatan Neraca & Utang (DER)
                3. Valuasi Singkat (Murah/Wajar/Mahal)
                4. Kesimpulan & Poin Risiko Utama
                """
                respon = model.generate_content(prompt)
                st.markdown(respon.text)
        except Exception as e:
            st.error(f"Gagal memproses data: {e}")
