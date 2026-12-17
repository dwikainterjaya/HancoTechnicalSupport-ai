import streamlit as st
from google import genai
import pypdf
import os

# 1. Konfigurasi Halaman Web
st.set_page_config(page_title="Hanco Inverter Support", page_icon="🤖")

# 2. SISTEM LOGIN (Username & Password)
USERNAME_BENAR = "user"
PASSWORD_BENAR = "hanco123"

st.sidebar.header("🔑 Login Sistem")
username_input = st.sidebar.text_input("Username:")
password_input = st.sidebar.text_input("Password:", type="password")

# Fungsi Ekstraksi PDF (dengan pembersihan spasi berlebih untuk hemat kuota token)
@st.cache_resource
def ekstrak_teks_pdf(nama_file):
    try:
        reader = pypdf.PdfReader(nama_file)
        teks_lengkap = ""
        for page in reader.pages:
            teks_halaman = page.extract_text() or ""
            baris_bersih = [line.strip() for line in teks_halaman.splitlines() if line.strip()]
            teks_lengkap += "\n".join(baris_bersih) + "\n"
        return teks_lengkap
    except Exception as e:
        st.error(f"Gagal membaca file PDF {nama_file}: {e}")
        return None

# Fungsi Membaca File Catatan Teknisi
@st.cache_resource
def baca_catatan_teknisi(nama_file):
    if os.path.exists(nama_file):
        try:
            with open(nama_file, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception as e:
            st.warning(f"Catatan teknisi {nama_file} gagal dibaca: {e}")
    return ""

# 3. Validasi Login
if username_input == USERNAME_BENAR and password_input == PASSWORD_BENAR:
    st.sidebar.success("Login Berhasil!")
    
    st.title("🤖 Hanco Inverter AI Technical Support")
    st.write("Asisten teknisi cerdas multi-model yang selalu siap membantu dalam Instalasi, Konfigurasi Parameter dan Troubleshooting.")

    # PILIHAN MODEL INVERTER
    tipe_inverter = st.selectbox(
        "Pilih Model Inverter Hanco yang ingin Anda tanyakan:",
        ("Hanco Seri S18", "Hanco Seri M3")
    )

    # Menentukan file PDF dan file catatan teknisi berdasarkan pilihan user
    if tipe_inverter == "Hanco Seri S18":
        nama_file_pdf = "S18 user manual.pdf"
        nama_file_catatan = "catatan_teknisi_S18"
    else:
        nama_file_pdf = "M3 user manual.pdf"
        nama_file_catatan = "catatan_teknisi_M3"

    # Proses ekstraksi teks dari PDF dan Catatan Teknisi yang dipilih
    referensi_manual = ekstrak_teks_pdf(nama_file_pdf)
    referensi_catatan = baca_catatan_teknisi(nama_file_catatan)

    # Form Pertanyaan
    pertanyaan = st.text_input(f"Ketik pertanyaan Anda tentang {tipe_inverter} di sini:")

    if st.button("Tanya AI Technical Support"):
        if not pertanyaan:
            st.warning("Silakan ketik pertanyaan Anda terlebih dahulu!")
        else:
            if referensi_manual:
                with st.spinner(f"AI sedang menganalisis manual book & catatan lapangan {tipe_inverter}..."):
                    try:
                        api_key_rahasia = st.secrets["GEMINI_API_KEY"]
                        client = genai.Client(api_key=api_key_rahasia)
                        
                        prompt_sistem = (
                            f"Anda adalah Senior Technical Support Engineer spesialis Inverter industri merek Hanco (khususnya {tipe_inverter}). "
                            f"Tugas Anda membantu teknisi dengan jawaban yang akurat dan mendalam.\n\n"
                            f"Aturan menjawab:\n"
                            f"1. Untuk kode parameter, rentang nilai (setting range), kode error (fault), dan wiring, WAJIB merujuk 100% pada dokumen manual book dan catatan teknisi lapangan {tipe_inverter} yang diberikan di bawah ini. Jangan mengarang kode parameter.\n"
                            f"2. Prioritaskan solusi praktis atau kasus khusus yang tertulis di 'Catatan Teknisi Lapangan' jika relevan dengan pertanyaan.\n"
                            f"3. Jika pengguna bertanya tentang konsep, cara kerja, kelebihan/kekurangan, atau rekomendasi aplikasi lapangan yang tidak dijelaskan rinci di buku manual, gunakan pengetahuan teknis VFD/otomasi industri Anda untuk menjelaskannya secara detail.\n"
                            f"4. Pisahkan secara jelas mana informasi yang tertulis di manual/catatan lapangan dan mana yang merupakan penjelasan teknis tambahan.\n\n"
                            f"--- DOKUMEN MANUAL BOOK {tipe_inverter} ---\n{referensi_manual}\n\n"
                            f"--- CATATAN TEKNISI LAPANGAN {tipe_inverter} ---\n{referensi_catatan}\n\n"
                            f"Pertanyaan Pengguna: {pertanyaan}"
                        )
                        
                        # Daftar model aktif Free Tier: otomatis pindah ke model berikutnya jika kuota habis (429)
                        daftar_model = [
                            "gemini-3.8-flash",
                            "gemini-3.6-flash",
                            "gemini-3.5-flash-lite",
                            "gemini-4-hydrogen"
                        ]
                        
                        response = None
                        model_terpakai = ""
                        
                        for nama_model in daftar_model:
                            try:
                                response = client.models.generate_content(
                                    model=nama_model,
                                    contents=prompt_sistem
                                )
                                model_terpakai = nama_model
                                break
                            except Exception as err:
                                pesan_err = str(err)
                                if "429" in pesan_err or "RESOURCE_EXHAUSTED" in pesan_err or "404" in pesan_err:
                                    continue
                                else:
                                    raise err
                        
                        if response:
                            st.subheader(f"Hasil Analisis AI untuk {tipe_inverter}:")
                            st.success(f"Jawaban ditemukan! (Menggunakan mesin: {model_terpakai})")
                            st.markdown(response.text)
                        else:
                            st.error("Semua kuota gratis harian model Gemini sedang penuh. Silakan coba lagi setelah reset harian atau aktifkan billing di Google AI Studio.")
                        
                    except Exception as e:
                        st.error(f"Terjadi kesalahan sistem: {e}")
else:
    st.title("🤖 Hanco Inverter AI Technical Support")
    st.info("Silakan masukkan Username dan Password yang benar pada panel di sebelah kiri untuk mengakses AI Support.")
    if username_input or password_input:
        st.sidebar.error("Username atau Password salah!")
