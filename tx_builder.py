import io
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from docx import Document

def create_pptx_file(slides_data, tema="Minimalis Akademik (Clean)"):
    """Mengubah list slide JSON menjadi file PowerPoint (.pptx) asli."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)  # Ukuran Widescreen 16:9
    prs.slide_height = Inches(7.5)

    # Palet warna berdasarkan pilihan tema di Sidebar
    themes = {
        "Minimalis Akademik (Clean)": {
            "bg": RGBColor(248, 250, 252),
            "title": RGBColor(15, 23, 42),
            "text": RGBColor(51, 65, 85),
            "accent": RGBColor(37, 99, 235),
            "box": RGBColor(226, 232, 240)
        },
        "Dark Modern (Elegan)": {
            "bg": RGBColor(15, 23, 42),
            "title": RGBColor(248, 250, 252),
            "text": RGBColor(203, 213, 225),
            "accent": RGBColor(245, 158, 11),
            "box": RGBColor(30, 41, 59)
        },
        "Corporate Navy Blue": {
            "bg": RGBColor(17, 24, 39),
            "title": RGBColor(255, 255, 255),
            "text": RGBColor(209, 213, 219),
            "accent": RGBColor(16, 185, 129),
            "box": RGBColor(31, 41, 55)
        }
    }
    t = themes.get(tema, themes["Minimalis Akademik (Clean)"])

    for idx, s in enumerate(slides_data):
        blank_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(blank_layout)

        # Background Slide
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = t["bg"]

        # Garis Aksen Atas
        header_bar = slide.shapes.add_shape(1, Inches(0.6), Inches(0.5), Inches(1.2), Inches(0.08))
        header_bar.fill.solid()
        header_bar.fill.fore_color.rgb = t["accent"]
        header_bar.line.fill.background()

        # Judul Slide
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.7), Inches(12.0), Inches(1.0))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = f"{s.get('slide_no', idx+1)}. {s.get('title', 'Judul Slide')}"
        p_title.font.size = Pt(30)
        p_title.font.bold = True
        p_title.font.color.rgb = t["title"]

        # Kolom Kiri: Poin-Poin Materi
        content_box = slide.shapes.add_textbox(Inches(0.6), Inches(1.9), Inches(7.3), Inches(4.8))
        tf_content = content_box.text_frame
        tf_content.word_wrap = True
        for p_idx, point in enumerate(s.get("points", [])):
            p = tf_content.paragraphs[0] if p_idx == 0 else tf_content.add_paragraph()
            p.text = f"•  {point}"
            p.font.size = Pt(20)
            p.font.color.rgb = t["text"]
            p.space_after = Pt(16)

        # Kolom Kanan: Kotak Placeholder Saran Visual
        visual_shape = slide.shapes.add_shape(1, Inches(8.3), Inches(1.9), Inches(4.4), Inches(4.5))
        visual_shape.fill.solid()
        visual_shape.fill.fore_color.rgb = t["box"]
        visual_shape.line.color.rgb = t["accent"]
        tf_vis = visual_shape.text_frame
        tf_vis.word_wrap = True
        p_vis = tf_vis.paragraphs[0]
        p_vis.text = f"🎨 SARAN VISUAL / GRAFIK:\n\n{s.get('visual', 'Tambahkan diagram atau gambar pendukung di area ini.')}"
        p_vis.font.size = Pt(15)
        p_vis.font.color.rgb = t["text"]

        # Masukkan Naskah Bicara ke Speaker Notes PowerPoint!
        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = f"[Estimasi: {s.get('duration', '-')}]\n\n{s.get('script', '')}"

    pptx_io = io.BytesIO()
    prs.save(pptx_io)
    pptx_io.seek(0)
    return pptx_io

def create_docx_script(slides_data, qa_data):
    """Membuat file Word (.docx) berisi naskah bicara lengkap + latihan Q&A."""
    doc = Document()
    doc.add_heading("Naskah Presentasi & Panduan Tanya Jawab", level=1)

    doc.add_heading("Bagian 1: Naskah Bicara per Slide", level=2)
    for s in slides_data:
        doc.add_heading(f"Slide {s.get('slide_no')}: {s.get('title')} ({s.get('duration', '')})", level=3)
        doc.add_paragraph(s.get("script", ""))

    if qa_data:
        doc.add_heading("Bagian 2: Prediksi Pertanyaan Dosen & Panduan Jawaban", level=2)
        for idx, q in enumerate(qa_data, 1):
            doc.add_paragraph(f"Q{idx}: {q.get('q')}", style="List Number")
            doc.add_paragraph(f"Saran Jawaban: {q.get('a')}")

    docx_io = io.BytesIO()
    doc.save(docx_io)
    docx_io.seek(0)
    return docx_io
