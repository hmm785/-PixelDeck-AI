import streamlit as st
import streamlit.components.v1 as components

def apply_custom_css(bg_mode="Gunung Pixel Hidup", custom_color="#1E293B"):
    if bg_mode == "Aesthetic Polos (Custom Warna)":
        bg_style = f"radial-gradient(circle at 20% 20%, {custom_color} 0%, #050811 100%) !important"
    else:
        bg_style = "transparent !important"

    st.markdown(f"""
    <style>
        .stApp {{
            background: {bg_style};
            color: #F8FAFC;
        }}
        [data-testid="stSidebar"] {{
            background-color: rgba(15, 23, 42, 0.85) !important;
            backdrop-filter: blur(12px);
            border-right: 1px solid rgba(255, 255, 255, 0.12);
        }}
        .glass-panel {{
            background: rgba(15, 23, 42, 0.82);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.15);
            border-radius: 14px;
            padding: 18px;
            margin-bottom: 14px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
        }}
        .slide-card {{
            background: rgba(30, 41, 59, 0.88);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(148, 163, 184, 0.25);
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 12px;
        }}
        .script-box {{
            background-color: rgba(15, 23, 42, 0.92);
            border-left: 3px solid #F59E0B;
            border-radius: 6px;
            padding: 12px;
            margin-top: 8px;
            font-size: 0.9rem;
        }}
        .visual-tip {{
            background-color: rgba(16, 185, 129, 0.15);
            border: 1px dashed #10B981;
            color: #A7F3D0;
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 0.8rem;
            margin-top: 8px;
        }}
        .stButton > button {{
            border-radius: 8px;
            font-weight: 600;
        }}
        iframe[height="1"] {{
            position: fixed !important;
            bottom: 0; right: 0;
            opacity: 0; pointer-events: none;
        }}
    </style>
    """, unsafe_allow_html=True)

def render_background(bg_mode, waktu="Sore", cuaca="Cerah"):
    is_visible = "block" if bg_mode == "Gunung Pixel Hidup" else "none"
    
    html_code = f"""
    <div data-sync="{bg_mode}-{waktu}-{cuaca}"></div>
    <script>
        const pWin = window.parent;
        const pDoc = pWin.document;

        let canvas = pDoc.getElementById('pixel-mountain-canvas');
        if (!canvas) {{
            canvas = pDoc.createElement('canvas');
            canvas.id = 'pixel-mountain-canvas';
            canvas.style.position = 'fixed';
            canvas.style.top = '0';
            canvas.style.left = '0';
            canvas.style.width = '100vw';
            canvas.style.height = '100vh';
            canvas.style.zIndex = '-1';
            canvas.style.pointerEvents = 'none';
            canvas.style.imageRendering = 'pixelated';
            pDoc.body.appendChild(canvas);
        }}

        // Update state langsung ke dataset canvas (super cepat & anti-stuck)
        canvas.style.display = "{is_visible}";
        canvas.dataset.waktu = "{waktu}";
        canvas.dataset.cuaca = "{cuaca}";
        // Hentikan timer lama jika ada, lalu pasang timer bersih
        if (pWin.PIXEL_TIMER) {{
            pWin.clearInterval(pWin.PIXEL_TIMER);
        }}

        const ctx = canvas.getContext('2d');
        const W = 240;
        const H = 135;
        canvas.width = W;
        canvas.height = H;

        const palettes = {{
            "Pagi": {{
                sky: ["#3B82F6", "#60A5FA", "#93C5FD", "#FDE68A"],
                sun: "#FEF08A", cloudMain: "#FFFBEB", cloudShadow: "#BFDBFE",
                mtnDark: "#334155", mtnLight: "#FDBA74", trees: "#14532D",
                grassLight: "#4ADE80", grassMid: "#22C55E", grassDark: "#15803D"
            }},
            "Siang": {{
                sky: ["#0284C7", "#0EA5E9", "#38BDF8", "#BAE6FD"],
                sun: "#FEF9C3", cloudMain: "#FFFFFF", cloudShadow: "#CBD5E1",
                mtnDark: "#3B4252", mtnLight: "#81A1C1", trees: "#166534",
                grassLight: "#65A30D", grassMid: "#4D7C0F", grassDark: "#365314"
            }},
            "Sore": {{
                sky: ["#9A3412", "#C2410C", "#EA580C", "#FB923C"],
                sun: "#FACC15", cloudMain: "#F97316", cloudShadow: "#9A3412",
                mtnDark: "#312E4B", mtnLight: "#F97316", trees: "#1E2923",
                grassLight: "#4D7C0F", grassMid: "#3F6212", grassDark: "#1A2E05"
            }},
            "Malam": {{
                sky: ["#020617", "#0F172A", "#1E1B4B", "#312E81"],
                sun: "#F8FAFC", cloudMain: "#334155", cloudShadow: "#1E293B",
                mtnDark: "#0F172A", mtnLight: "#4338CA", trees: "#090D16",
                grassLight: "#1E293B", grassMid: "#0F172A", grassDark: "#020617"
            }}
        }};

        if (!pWin.PIXEL_CLOUDS) {{
            pWin.PIXEL_CLOUDS = [
                {{x: 10, y: 14, w: 45, h: 4, speed: 0.12}},
                {{x: 80, y: 22, w: 60, h: 5, speed: 0.08}},
                {{x: 160, y: 12, w: 50, h: 4, speed: 0.14}},
                {{x: 40, y: 35, w: 35, h: 3, speed: 0.06}},
                {{x: 130, y: 38, w: 55, h: 4, speed: 0.10}}
            ];
            pWin.PIXEL_RAIN = Array.from({{length: 80}}, () => ({{
                x: Math.random() * W, y: Math.random() * H, speed: 3.2 + Math.random() * 2.5
            }}));
            pWin.PIXEL_STARS = Array.from({{length: 35}}, () => ({{
                x: Math.floor(Math.random() * W), y: Math.floor(Math.random() * 65), blink: Math.random() * 100
            }}));
            pWin.PIXEL_FRAME = 0;
        }}

        function drawRect(x, y, w, h, color) {{
            ctx.fillStyle = color;
            ctx.fillRect(Math.floor(x), Math.floor(y), Math.floor(w), Math.floor(h));
        }}

        function renderFrame() {{
            const cEl = pDoc.getElementById('pixel-mountain-canvas');
            if (!cEl || cEl.style.display === "none") return;

            pWin.PIXEL_FRAME++;
            const frame = pWin.PIXEL_FRAME;
            const wMode = cEl.dataset.waktu || "Sore";
            const cMode = cEl.dataset.cuaca || "Cerah";
            let p = JSON.parse(JSON.stringify(palettes[wMode] || palettes["Sore"]));

            if (cMode === "Mendung" || cMode === "Hujan") {{
                p.sky = wMode === "Malam" 
                    ? ["#090D16", "#111827", "#1F2937", "#374151"] 
                    : ["#334155", "#475569", "#64748B", "#94A3B8"];
                p.cloudMain = "#64748B";
                p.cloudShadow = "#334155";
                p.mtnLight = p.mtnDark;
            }}

            // 1. Langit
            let bandH = Math.ceil(90 / p.sky.length);
            p.sky.forEach((col, idx) => drawRect(0, idx * bandH, W, bandH + 1, col));

            // 2. Bintang
            if (wMode === "Malam" && cMode !== "Mendung" && cMode !== "Hujan") {{
                pWin.PIXEL_STARS.forEach(s => {{
                    if ((frame + Math.floor(s.blink)) % 40 < 28) drawRect(s.x, s.y, 1, 1, "#FFFFFF");
                }});
            }}

            // 3. Matahari / Bulan & Sinar Bersinar
            if (cMode !== "Mendung" && cMode !== "Hujan") {{
                let sunX = 82;
                let sunY = wMode === "Siang" ? 32 : 62;
                let r = 13;
                for (let y = -r; y <= r; y++) {{
                    for (let x = -r; x <= r; x++) {{
                        if (x * x + y * y <= r * r) drawRect(sunX + x, sunY + y, 1, 1, p.sun);
                    }}
                }}
                if (cMode === "Bersinar") {{
                    ctx.fillStyle = "rgba(254, 240, 138, 0.20)";
                    for (let b = -2; b <= 2; b++) {{
                        let offset = Math.sin(frame * 0.08 + b) * 5;
                        ctx.beginPath();
                        ctx.moveTo(sunX, sunY);
                        ctx.lineTo(sunX + b * 35 + offset - 15, 90);
                        ctx.lineTo(sunX + b * 35 + offset + 15, 90);
                        ctx.closePath();
                        ctx.fill();
                    }}
                }}
            }}

            // 4. Awan Bergerak
            pWin.PIXEL_CLOUDS.forEach(c => {{
                c.x += c.speed;
                if (c.x > W) c.x = -c.w;
                drawRect(c.x, c.y, c.w, c.h, p.cloudMain);
                drawRect(c.x + 4, c.y - 2, c.w - 10, 2, p.cloudMain);
                drawRect(c.x + 2, c.y + c.h, c.w - 4, 1, p.cloudShadow);
            }});

            // 5. Gunung Puncak Ganda
            for (let i = 0; i < 22; i++) {{
                drawRect(38 - i, 64 + i, i * 2 + 2, 1, p.mtnDark);
                if (i < 14 && cMode !== "Mendung" && cMode !== "Hujan") drawRect(38 - i, 64 + i, Math.floor(i * 0.6), 1, p.mtnLight);
            }}
            for (let i = 0; i < 42; i++) {{
                let peakX = 148, leftW = Math.floor(i * 1.4), rightW = Math.floor(i * 1.1);
                drawRect(peakX - leftW, 46 + i, leftW + rightW, 1, p.mtnDark);
                if (cMode !== "Mendung" && cMode !== "Hujan") drawRect(peakX - leftW, 46 + i, Math.floor(leftW * 0.45), 1, p.mtnLight);
            }}

            // 6. Pepohonan & Padang Rumput
            for (let x = 0; x < W; x += 3) {{
                let treeH = 6 + Math.floor(Math.sin(x * 0.2) * 3 + Math.cos(x * 0.5) * 2);
                drawRect(x, 88 - treeH, 3, treeH + 4, p.trees);
            }}
            drawRect(0, 90, W, 15, p.grassLight);
            drawRect(0, 105, W, 15, p.grassMid);
            drawRect(0, 120, W, 15, p.grassDark);
            for (let x = 0; x < W; x += 2) {{
                let blade = (x * 7) % 6;
                drawRect(x, 118 - blade, 1, blade + 4, p.grassDark);
                drawRect(x + 1, 103 - (blade % 4), 1, 3, p.grassMid);
            }}

            // 7. Hujan Deras Pixel
            if (cMode === "Hujan") {{
                pWin.PIXEL_RAIN.forEach(r => {{
                    r.y += r.speed; r.x -= 0.7;
                    if (r.y > H) {{ r.y = 0; r.x = Math.random() * W; }}
                    if (r.x < 0) r.x = W;
                    drawRect(r.x, r.y, 1, 4, "#93C5FD");
                }});
            }}
        }}

        renderFrame();
        pWin.PIXEL_TIMER = pWin.setInterval(renderFrame, 35);
    </script>
    """
    components.html(html_code, height=1, width=1)
