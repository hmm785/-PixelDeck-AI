import json
from pypdf import PdfReader
from docx import Document
from groq import Groq

def extract_text_from_file(uploaded_file):
    """Mengekstrak teks dari file PDF atau DOCX yang diunggah."""
    if uploaded_file is None:
        return ""
    
    file_name = uploaded_file.name.lower()
    text = ""
    try:
        if file_name.endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        elif file_name.endswith(".docx"):
            doc = Document(uploaded_file)
            for para in doc.paragraphs:
                text += para.text + "\n"
    except Exception as e:
        return f"Error membaca file: {str(e)}"
    
    return text[:25000]

def get_best_groq_model(client):
    """Mendeteksi otomatis model aktif terbaik di akun Groq pengguna."""
    try:
        models = client.models.list().data
        available_ids = [m.id for m in models]
        # Urutan prioritas model chat/JSON terbaik (abaikan whisper/tts/guard)
        preferred_keywords = ["llama-3.3", "llama-3.1-70b", "llama3-70b", "qwen", "deepseek", "llama-3.1-8b", "llama3-8b", "gemma"]
        for kw in preferred_keywords:
            for mid in available_ids:
                if kw in mid.lower() and "whisper" not in mid.lower() and "guard" not in mid.lower():
                    return mid
        # Fallback ke model non-audio pertama yang tersedia
        for mid in available_ids:
            if "whisper" not in mid.lower() and "tts" not in mid.lower() and "guard" not in mid.lower():
                return mid
    except Exception:
        pass
    return "llama-3.1-8b-instant"

def generate_slides_with_gemini(api_key, source_text, user_idea, konteks, durasi, bahasa):
    """Menghasilkan struktur slide, naskah bicara, dan Q&A menggunakan Groq API."""
    client = Groq(api_key=api_key)
    active_model = get_best_groq_model(client)
    
    prompt = f"""
    Kamu adalah asisten akademik ahli penyusun presentasi sidang dan pitching.
    Buatkan materi presentasi terstruktur berdasarkan data berikut:
    - Konteks Presentasi: {konteks}
    - Target Durasi: {durasi}
    - Bahasa & Mode Output: {bahasa}
    - Arahan Ide Khusus dari Pengguna: {user_idea if user_idea else "Tidak ada arahan khusus"}
    
    Bahan Referensi / Dokumen:
    {source_text}
    
    ATURAN PENTING:
    1. Setiap slide maksimal berisi 3-4 poin singkat dan padat (jangan paragraf panjang).
    2. Jika mode bahasa adalah Bilingual, buat 'title' dan 'points' dalam Bahasa Inggris akademik, sedangkan 'script' (naskah bicara) dalam Bahasa Indonesia formal.
    3. Buat 'script' berupa kalimat lisan natural yang siap diucapkan presenter di depan dosen/audiens.
    4. Buat 3 prediksi pertanyaan kritis dosen penguji beserta panduan jawabannya.
    
    Wajib kembalikan HANYA JSON murni dengan format persis seperti ini:
    {{
        "slides": [
            {{
                "slide_no": 1,
                "title": "Judul Slide",
                "points": ["Poin 1", "Poin 2", "Poin 3"],
                "visual": "Saran grafik/diagram/gambar untuk slide ini",
                "script": "Teks naskah bicara lengkap untuk slide ini...",
                "duration": "45 detik"
            }}
        ],
        "qa": [
            {{
                "q": "Pertanyaan kritis dosen?",
                "a": "Panduan jawaban terbaik..."
            }}
        ]
    }}
    """
    
    response = client.chat.completions.create(
        model=active_model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.4
    )
    
    data = json.loads(response.choices[0].message.content)
    return data.get("slides", []), data.get("qa", [])

def revise_slides_with_gemini(api_key, current_slides, user_instruction, bahasa, durasi):
    """Merevisi slide atau membuat slide dari nol melalui chat AI Co-Pilot menggunakan Groq."""
    client = Groq(api_key=api_key)
    active_model = get_best_groq_model(client)
    
    if not current_slides:
        slides, qa = generate_slides_with_gemini(
            api_key=api_key,
            source_text=user_instruction,
            user_idea=user_instruction,
            konteks="Presentasi Akademik / Umum",
            durasi=durasi,
            bahasa=bahasa
        )
        return slides, qa, "Siap! Saya sudah buatkan draf slide dan naskah bicara berdasarkan idemu di sebelah kiri. Ada bagian yang mau disesuaikan lagi?"

    prompt = f"""
    Kamu adalah AI Co-Pilot penyusun presentasi. Pengguna memberikan instruksi revisi/diskusi berikut:
    Instruksi Pengguna: "{user_instruction}"
    Mode Bahasa: {bahasa}
    
    Data Slide Saat Ini (JSON):
    {json.dumps(current_slides, ensure_ascii=False)}
    
    Tugasmu:
    1. Perbarui daftar 'slides' di atas sesuai permintaan pengguna (bisa mengubah isi, mempersingkat, menambah slide, atau mengubah gaya bahasa naskah).
    2. Pastikan setiap slide tetap padat (maksimal 3-4 poin) dan 'slide_no' berurutan rapi.
    3. Berikan balasan percakapan singkat ('reply_message') yang ramah dan jelas menjelaskan perubahan apa yang sudah kamu lakukan.
    
    Kembalikan HANYA JSON murni dengan format:
    {{
        "reply_message": "Penjelasan singkat hasil revisi untuk ditampilkan di chat...",
        "slides": [ ...array slide yang sudah diperbarui... ]
    }}
    """
    
    response = client.chat.completions.create(
        model=active_model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.4
    )
    
    data = json.loads(response.choices[0].message.content)
    return data.get("slides", current_slides), None, data.get("reply_message", "Slide berhasil diperbarui!")
