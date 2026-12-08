import streamlit as st
from google import genai
from google.genai import types
import pypdf
import os

# 1. Konfigurasi Halaman Web
st.set_page_config(page_title="Hanco Inverter Support", page_icon="🤖")

st.title("🤖 Hanco Inverter AI Technical Support")
st.write("Asisten cerdas untuk analisis manual book dan troubleshooting Inverter Hanco.")

# 2. Panel Kiri (Sidebar): API Key & Pilihan Seri Inverter
st.sidebar.header("Konfigurasi Akses")
user_api_key = st.sidebar.text_input("Masukkan Gemini API Key Anda:", type="password")
st.sidebar.markdown("[Dapatkan API Key Gratis di Sini](https://google.com)")

st.sidebar.divider()
st.sidebar.header("Pilih Tipe Inverter")
seri_inverter = st.sidebar.selectbox(
    "Seri Manual Book:",
    ["Hanco Seri M3", "Hanco Seri S18"]
)

# Menentukan file PDF berdasarkan pilihan dropdown
file_manual_terpilih = "M3 user manual.pdf" if seri_inverter == "Hanco Seri M3" else "S18 user manual.pdf"

# 3. Fungsi Ekstraksi Multi-Dokumen (PDF Manual + Catatan Teknisi)
@st.cache_resource
def muat_basis_pengetahuan(nama_pdf):
    daftar_file = [nama_pdf, "catatan_teknisi_M3.txt"]
    teks_gabungan = ""
    
    for nama_file in daftar_file:
        if os.path.exists(nama_file):
            teks_gabungan += f"\n--- MULAI DOKUMEN: {nama_file} ---\n"
            try:
                if nama_file.endswith(".pdf"):
                    reader = pypdf.PdfReader(nama_file)
                    for page in reader.pages:
                        teks_gabungan += (page.extract_text() or "") + "\n"
                else:
                    with open(nama_file, "r", encoding="utf-8") as f:
                        teks_gabungan += f.read() + "\n"
            except Exception as e:
                st.error(f"Gagal membaca {nama_file}: {e}")
            teks_gabungan += f"\n--- AKHIR DOKUMEN: {nama_file} ---\n"
            
    return teks_gabungan if teks_gabungan else None

referensi_manual = muat_basis_pengetahuan(file_manual_terpilih)

# 4. Form Pertanyaan Utama
st.info(f"📘 Dokumen aktif saat ini: **{seri_inverter}** (`{file_manual_terpilih}`)")
pertanyaan = st.text_input("Ketik pertanyaan Anda di sini (Contoh: Jelaskan masing-masing kelebihan dan kekurangan mode pada F0.25):")

if st.button("Tanya AI Technical Support"):
    if not user_api_key:
        st.warning("Silakan masukkan Gemini API Key Anda di panel sebelah kiri terlebih dahulu!")
    elif not pertanyaan:
        st.warning("Silakan ketik pertanyaan Anda terlebih dahulu!")
    else:
        if referensi_manual:
            with st.spinner(f"AI sedang menganalisis manual {seri_inverter} dan pengetahuan teknis..."):
                try:
                    client = genai.Client(api_key=user_api_key)
                    
                    instruksi_sistem = (
                        f"Anda adalah Senior Technical Support Engineer spesialis Inverter/VFD industri merek Hanco (khususnya {seri_inverter}). "
                        "Tugas Anda membantu teknisi lapangan dengan jawaban yang akurat, praktis, dan mendalam.\n\n"
                        "ATURAN MENJAWAB:\n"
                        "1. AKURASI MANUAL: Untuk kode parameter, rentang nilai (setting range), kode error (fault), dan wiring, "
                        "WAJIB merujuk 100% pada dokumen referensi yang diberikan. Jangan mengarang kode parameter.\n"
                        "2. ELABORASI TEKNIS: Jika pengguna bertanya tentang konsep, cara kerja, kelebihan/kekurangan, atau "
                        "rekomendasi aplikasi lapangan (seperti pompa, conveyor, fan) yang tidak dijelaskan rinci di manual, "
                        "gunakan pengetahuan ahli Anda di bidang teknik otomasi industri dan VFD untuk menjelaskannya secara detail.\n"
                        "3. STRUKTUR JAWABAN: Pisahkan secara jelas antara bagian 'Data Resmi Manual' dan 'Penjelasan Teknis & Aplikasi Lapangan' "
                        "agar teknisi tahu mana yang tertulis di buku manual dan mana yang merupakan analisis teknis tambahan."
                    )
                    
                    konten_pengguna = (
                        f"Berikut adalah dokumen referensi:\n{referensi_manual}\n\n"
                        f"Pertanyaan Teknisi: {pertanyaan}"
                    )
                    
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=konten_pengguna,
                        config=types.GenerateContentConfig(
                            system_instruction=instruksi_sistem,
                            temperature=0.3
                        )
                    )
                    
                    st.subheader(f"Hasil Analisis AI untuk {seri_inverter}:")
                    st.success("Jawaban ditemukan!")
                    st.markdown(response.text)
                    
                except Exception as e:
                    st.error(f"Terjadi kesalahan saat menghubungi AI: {e}\nPastikan API Key Anda valid dan kuota mencukupi.")
