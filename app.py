import streamlit as st
import json
from datetime import datetime
from theme_engine import apply_custom_css, render_background
from ai_engine import extract_text_from_file, generate_slides_with_gemini, revise_slides_with_gemini
from pptx_builder import create_pptx_file, create_docx_script

# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="PixelDeck AI - Skripsi to PPT & Co-Pilot",
    page_icon="🏔️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. INISIALISASI SESSION STATE
# ==========================================
if "history" not in st.session_state:
    st.session_state.history = []
if "current_slides" not in st.session_state:
    st.session_state.current_slides = []
if "qa_list" not in st.session_state:
    st.session_state.qa_list = []
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": "Halo! Saya **Gemini AI Co-Pilot** kamu. Masukkan API Key di Sidebar kiri, lalu upload draf skripsi/makalah atau langsung ketik ide presentasimu di bawah!"
        }
    ]

# State Display & Desktop
if "bg_mode" not in st.session_state:
    st.session_state.bg_mode = "Gunung Pixel Hidup"
if "waktu_pilihan" not in st.session_state:
    st.session_state.waktu_pilihan = "Sore"
if "cuaca_pilihan" not in st.session_state:
    st.session_state.cuaca_pilihan = "Cerah"
if "desktop_color" not in st.session_state:
    st.session_state.desktop_color = "#1E293B"
# ==========================================
# 3. SIDEBAR: API KEY, PENGATURAN, & RIWAYAT
# ==========================================
with st.sidebar:
    st.markdown("## 🏔️ PixelDeck AI")
    st.caption("Workspace Presentasi & AI Co-Pilot")
    
    # Input API Key (Bisa diisi user atau otomatis dari secrets saat deploy)
    default_key = st.secrets.get("GEMINI_API_KEY", "") if "GEMINI_API_KEY" in st.secrets else ""
    api_key = st.text_input(
        "🔑 Gemini API Key",
        value=default_key,
        type="password",
        placeholder="Tempel AIzaSy... di sini",
        help="Dapatkan API Key gratis di Google AI Studio."
    )

    if st.button("➕ Buat Presentasi Baru", use_container_width=True):
        st.session_state.current_slides = []
        st.session_state.qa_list = []
        st.session_state.chat_messages = [
            {"role": "assistant", "content": "Sesi baru siap! Mau bahas topik presentasi apa hari ini?"}
        ]
        st.rerun()

    st.divider()

    # --- PENGATURAN PRESENTASI ---
    st.markdown("### ⚙️ Pengaturan Presentasi")
    konteks = st.selectbox(
        "1. Konteks",
        ["Sidang Skripsi / Tesis", "Seminar Proposal (Sempro)", "Presentasi Tugas Kuliah", "Lomba / Pitching PKM"]
    )
    durasi = st.radio(
        "2. Target Durasi",
        ["5 Menit (~6-8 Slide)", "10 Menit (~10-12 Slide)", "15 Menit (~15 Slide)"]
    )
    bahasa = st.selectbox(
        "3. Bahasa & Mode Output",
        [
            "Indonesia (Formal Akademik)",
            "Indonesia (Semi-Formal Komunikatif)",
            "Bilingual (Slide Inggris, Naskah Indonesia)",
            "English (Academic English)"
        ]
    )
    tema_ppt = st.selectbox(
        "4. Tema Desain File .PPTX",
        ["Minimalis Akademik (Clean)", "Dark Modern (Elegan)", "Corporate Navy Blue"]
    )

    st.divider()

    # --- RIWAYAT & SESI PROYEK (POJOK KIRI BAWAH) ---
    st.markdown("### 🕒 Riwayat & Sesi Proyek")
    if len(st.session_state.history) == 0:
        st.caption("Belum ada riwayat versi tersimpan.")
    else:
        for idx, item in enumerate(reversed(st.session_state.history)):
            if st.button(f"📄 {item['version']} ({item['time']})", key=f"hist_{idx}", use_container_width=True):
                st.session_state.current_slides = item["slides"]
                st.toast(f"Memuat {item['version']}!")

    col_save, col_load = st.columns(2)
    with col_save:
        if st.session_state.current_slides:
            session_json = json.dumps({
                "slides": st.session_state.current_slides,
                "qa": st.session_state.qa_list
            }, indent=2)
            st.download_button(
                "💾 Simpan",
                data=session_json,
                file_name="sesi_presentasi.json",
                mime="application/json",
                use_container_width=True
            )
        else:
            st.button("💾 Simpan", disabled=True, use_container_width=True)

    with col_load:
        uploaded_session = st.file_uploader("📂 Muat", type=["json"], label_visibility="collapsed")
        if uploaded_session is not None:
            loaded_data = json.load(uploaded_session)
            st.session_state.current_slides = loaded_data.get("slides", [])
            st.session_state.qa_list = loaded_data.get("qa", [])
            st.toast("Sesi proyek berhasil dimuat!")

# ==========================================
# 4. HEADER & KONTROL DISPLAY + DESKTOP (KANAN ATAS)
# ==========================================
col_title, col_disp, col_desk = st.columns([2.2, 1, 1])

with col_title:
    st.markdown("""
    <div class="glass-panel" style="padding: 14px 18px; margin-bottom: 10px;">
        <h2 style="margin:0; font-size: 1.55rem;">🏔️ Skripsi-to-PPT & Naskah</h2>
        <p style="margin:2px 0 0 0; font-size: 0.85rem; color: #CBD5E1;">Susun slide padat & naskah bicara bersama AI Co-Pilot.</p>
    </div>
    """, unsafe_allow_html=True)

with col_disp:
    with st.popover("🌤️ Set Display", use_container_width=True):
        st.markdown("**Suasana Gunung Pixel**")
        st.selectbox("Waktu", ["Sore", "Pagi", "Siang", "Malam"], key="waktu_pilihan")
        st.selectbox("Cuaca", ["Cerah", "Bersinar", "Mendung", "Hujan"], key="cuaca_pilihan")

with col_desk:
    with st.popover("🖥️ Desktop", use_container_width=True):
        st.markdown("**Mode Latar Belakang**")
        st.radio(
            "Pilih Tampilan:",
            ["Gunung Pixel Hidup", "Aesthetic Polos (Custom Warna)"],
            key="bg_mode"
        )
        if st.session_state.bg_mode == "Aesthetic Polos (Custom Warna)":
            st.color_picker("🎨 Warna Desktop:", key="desktop_color")
# ==========================================
# 5. AREA UTAMA: SPLIT WORKSPACE (DOKUMEN + GEMINI CHAT)
# ==========================================
col_workspace, col_chat = st.columns([1.35, 1])

# --- KOLOM KIRI: INPUT BAHAN & PREVIEW SLIDE ---
with col_workspace:
    with st.expander("📄 1. Upload Bahan Dokumen / Teks (Klik untuk buka/tutup)", expanded=len(st.session_state.current_slides) == 0):
        tab_file, tab_text = st.tabs(["Upload PDF / DOCX", "Tempel Teks Manual"])
        with tab_file:
            uploaded_doc = st.file_uploader("Unggah draf skripsi atau makalah", type=["pdf", "docx"])
        with tab_text:
            manual_text = st.text_area("Tempel materi teks di sini", height=100)
        
        ide_awal = st.text_input("💡 Fokus / Arahan Awal (Opsional):", placeholder="Misal: Fokuskan di hasil pengujian Bab 4...")
        
        if st.button("✨ Generate Slide dari Bahan Ini", type="primary", use_container_width=True):
            if not api_key:
                st.error("⚠️ Masukkan Gemini API Key dulu di Sidebar sebelah kiri!")
            else:
                raw_text = extract_text_from_file(uploaded_doc) if uploaded_doc else manual_text
                if not raw_text.strip() and not ide_awal.strip():
                    st.warning("⚠️ Unggah file PDF/DOCX, tempel teks, atau isi arahan ide terlebih dahulu.")
                else:
                    with st.spinner("🧠 Gemini sedang membaca dokumen & menyusun slide + naskah..."):
                        try:
                            slides, qa = generate_slides_with_gemini(
                                api_key=api_key,
                                source_text=raw_text or ide_awal,
                                user_idea=ide_awal,
                                konteks=konteks,
                                durasi=durasi,
                                bahasa=bahasa
                            )
                            st.session_state.current_slides = slides
                            st.session_state.qa_list = qa
                            versi_lbl = f"v{len(st.session_state.history) + 1} - Generate"
                            st.session_state.history.append({
                                "version": versi_lbl,
                                "time": datetime.now().strftime("%H:%M"),
                                "slides": slides
                            })
                            st.session_state.chat_messages.append({
                                "role": "assistant",
                                "content": f"Draf slide selesai dibuat (**{versi_lbl}**)! Silakan cek di sebelah kiri, atau beri tahu kalau ada slide yang mau diubah."
                            })
                            st.rerun()
                        except Exception as e:
                            st.error(f"Terjadi kesalahan saat memanggil Gemini API: {e}")

    # Tampilkan Hasil Slide & Naskah jika sudah ada
    if st.session_state.current_slides:
        tab_s, tab_q = st.tabs(["🖥️ Preview Slide & Naskah", "🧠 Latihan Q&A Dosen"])
        with tab_s:
            for slide in st.session_state.current_slides:
                points_html = "".join([f"<li>{p}</li>" for p in slide.get("points", [])])
                st.markdown(f"""
                <div class="slide-card">
                    <div style="display:flex; justify-content:space-between;">
                        <span style="color:#FBBF24; font-weight:700; font-size:0.85rem;">SLIDE {slide.get('slide_no', '')}</span>
                        <span style="background:#1D4ED8; padding:2px 8px; border-radius:12px; font-size:0.75rem;">⏱️ {slide.get('duration', '45 detik')}</span>
                    </div>
                    <h4 style="margin:6px 0; color:#F8FAFC;">{slide.get('title', '')}</h4>
                    <ul style="color:#CBD5E1; padding-left:18px; margin-bottom:8px;">
                        {points_html}
                    </ul>
                    <div class="visual-tip">🎨 <b>Saran Visual:</b> {slide.get('visual', '')}</div>
                    <div class="script-box">
                        <span style="color:#93C5FD; font-weight:700;">🎙️ Naskah Bicara:</span><br>
                        <i style="color:#E2E8F0;">"{slide.get('script', '')}"</i>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Generate file .PPTX & .DOCX asli siap unduh
            pptx_buffer = create_pptx_file(st.session_state.current_slides, tema=tema_ppt)
            docx_buffer = create_docx_script(st.session_state.current_slides, st.session_state.qa_list)

            col_d1, col_d2 = st.columns(2)
            with col_d1:
                st.download_button(
                    label="📥 Download .PPTX Final",
                    data=pptx_buffer,
                    file_name="Presentasi_Sidang_AI.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    type="primary",
                    use_container_width=True
                )
            with col_d2:
                st.download_button(
                    label="📝 Download Naskah .DOCX",
                    data=docx_buffer,
                    file_name="Naskah_Presentasi_AI.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )

        with tab_q:
            if not st.session_state.qa_list:
                st.info("Belum ada daftar Q&A untuk sesi ini.")
            else:
                for idx, item in enumerate(st.session_state.qa_list, 1):
                    with st.expander(f"❓ Pertanyaan {idx}: {item.get('q', '')}", expanded=True):
                        st.write(f"💡 **Saran Jawaban:** {item.get('a', '')}")
    else:
        st.markdown("""
        <div class="glass-panel" style="text-align:center; padding:45px 20px;">
            <h3 style="color:#F8FAFC;">👈 Mulai dari Bahan atau Chat AI 👉</h3>
            <p style="color:#CBD5E1;">Masukkan API Key di kiri, lalu upload dokumen di atas atau langsung ketik ide presentasimu di panel <b>AI Co-Pilot Chat</b> di sebelah kanan!</p>
        </div>
        """, unsafe_allow_html=True)

# --- KOLOM KANAN: GEMINI AI CO-PILOT CHAT (SELALU AKTIF) ---
with col_chat:
    st.markdown("""
    <div class="glass-panel" style="padding:12px 16px; margin-bottom:10px;">
        <h4 style="margin:0; color:#FBBF24;">💬 Gemini AI Co-Pilot</h4>
        <span style="font-size:0.8rem; color:#CBD5E1;">Diskusi ide, buat slide dari nol, atau revisi real-time</span>
    </div>
    """, unsafe_allow_html=True)

    chat_box = st.container(height=460)
    with chat_box:
        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    if user_prompt := st.chat_input("Tulis ide atau perintah revisi slide..."):
        if not api_key:
            st.error("⚠️ Masukkan Gemini API Key dulu di Sidebar sebelah kiri!")
        else:
            st.session_state.chat_messages.append({"role": "user", "content": user_prompt})
            with st.spinner("🤖 AI Co-Pilot sedang memproses..."):
                try:
                    updated_slides, new_qa, ai_reply = revise_slides_with_gemini(
                        api_key=api_key,
                        current_slides=st.session_state.current_slides,
                        user_instruction=user_prompt,
                        bahasa=bahasa,
                        durasi=durasi
                    )
                    st.session_state.current_slides = updated_slides
                    if new_qa:
                        st.session_state.qa_list = new_qa

                    versi_lbl = f"v{len(st.session_state.history) + 1} - Chat AI"
                    st.session_state.history.append({
                        "version": versi_lbl,
                        "time": datetime.now().strftime("%H:%M"),
                        "slides": updated_slides
                    })
                    st.session_state.chat_messages.append({"role": "assistant", "content": ai_reply})
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal memproses instruksi: {e}")

# ==========================================
# 6. RENDER TEMA & BACKGROUND PALING AKHIR
# ==========================================
apply_custom_css(st.session_state.bg_mode, st.session_state.desktop_color)
render_background(st.session_state.bg_mode, st.session_state.waktu_pilihan, st.session_state.cuaca_pilihan)
