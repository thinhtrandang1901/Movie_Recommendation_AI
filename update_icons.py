from pathlib import Path
import shutil

app = Path("app/streamlit_app.py")
if not app.exists():
    raise SystemExit("Khong tim thay app/streamlit_app.py")

# Sao luu truoc khi sua
backup = Path("app/streamlit_app_before_icons.py")
shutil.copy2(app, backup)

s = app.read_text(encoding="utf-8")

# 1. Bo emoji khoi dieu huong, giu nguyen logic chuyen trang
replacements = {
    '"🏠 Trang chủ"': '"Trang chủ"',
    '"🔥 Phim phổ biến"': '"Phim phổ biến"',
    '"🎯 Phim tương tự"': '"Phim tương tự"',
    '"👤 Gợi ý cá nhân"': '"Gợi ý cá nhân"',
    '"🔎 Tra cứu phim"': '"Tra cứu phim"',
    '"📊 Phân tích dữ liệu"': '"Phân tích dữ liệu"',
    '"🧠 Đánh giá mô hình"': '"Đánh giá mô hình"',
    '"ℹ️ Giới thiệu dự án"': '"Giới thiệu dự án"',
    '### ĐIỀU HƯỚNG': '### ĐIỀU HƯỚNG',
    '### 📌 THÔNG TIN HỆ THỐNG': '### THÔNG TIN HỆ THỐNG',
    'if page == "🏠 Trang chủ":': 'if page == "Trang chủ":',
    'elif page == "🔥 Phim phổ biến":': 'elif page == "Phim phổ biến":',
    'elif page == "🎯 Phim tương tự":': 'elif page == "Phim tương tự":',
    'elif page == "👤 Gợi ý cá nhân":': 'elif page == "Gợi ý cá nhân":',
    'elif page == "🔎 Tra cứu phim":': 'elif page == "Tra cứu phim":',
    'elif page == "📊 Phân tích dữ liệu":': 'elif page == "Phân tích dữ liệu":',
    'elif page == "🧠 Đánh giá mô hình":': 'elif page == "Đánh giá mô hình":',
    'elif page == "ℹ️ Giới thiệu dự án":': 'elif page == "Giới thiệu dự án":',
}

for old, new in replacements.items():
    s = s.replace(old, new)

# 2. Logo SVG
s = s.replace(
    '<div class="sidebar-brand">🎬 MOVIE AI</div>',
    '''<div class="sidebar-brand">
            <svg class="brand-svg" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M4 7h16v13H4z"/>
                <path d="M4 7l2-4h14l-2 4"/>
                <path d="M8 3l3 4M14 3l3 4"/>
                <path d="M8 12h8M8 16h5"/>
            </svg>
            <span>MOVIE AI</span>
        </div>'''
)

# 3. Icon SVG cho cac the tinh nang
icons = {
    '🔥': '''<svg class="feature-svg" viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 22a7 7 0 0 0 7-7c0-4-3-6-4-10-2 2-3 4-3 6-2-1-3-3-3-5-3 3-5 6-5 10a8 8 0 0 0 8 6Z"/>
        <path d="M12 22a4 4 0 0 0 4-4c0-2-2-4-3-5-1 2-2 3-2 5a3 3 0 0 0 1 4Z"/>
    </svg>''',
    '🎯': '''<svg class="feature-svg" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="9"/>
        <circle cx="12" cy="12" r="5"/>
        <circle cx="12" cy="12" r="1"/>
        <path d="m16 8 5-5M17 3h4v4"/>
    </svg>''',
    '👤': '''<svg class="feature-svg" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="8" r="4"/>
        <path d="M5 21a7 7 0 0 1 14 0"/>
    </svg>''',
    '📊': '''<svg class="feature-svg" viewBox="0 0 24 24" aria-hidden="true">
        <path d="M3 3v18h18"/>
        <path d="m8 14 4-4 3 3 6-7"/>
        <path d="M17 6h4v4"/>
    </svg>'''
}

for emoji, svg in icons.items():
    s = s.replace(
        f'<div class="feature-icon">{emoji}</div>',
        f'<div class="feature-icon">{svg}</div>'
    )

# 4. Thay cac bieu tuong tieu de
s = s.replace(
    '<div class="section-title">✦ KHÁM PHÁ TÍNH NĂNG</div>',
    '<div class="section-title"><span class="title-accent">✧</span> KHÁM PHÁ TÍNH NĂNG</div>'
)
s = s.replace(
    '<div class="section-title">🏆 PHIM NỔI BẬT</div>',
    '<div class="section-title"><span class="title-accent">✧</span> PHIM NỔI BẬT</div>'
)

# 5. Them CSS cho logo va SVG icon
style = """
<style>
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 10px;
}
.brand-svg {
    width: 29px;
    height: 29px;
    fill: none;
    stroke: #38BDF8;
    stroke-width: 1.7;
    stroke-linecap: round;
    stroke-linejoin: round;
    flex-shrink: 0;
}
.feature-icon {
    display: flex;
    align-items: center;
    min-height: 42px;
    margin-bottom: 12px;
}
.feature-svg {
    width: 30px;
    height: 30px;
    fill: none;
    stroke: #38BDF8;
    stroke-width: 1.65;
    stroke-linecap: round;
    stroke-linejoin: round;
    filter: drop-shadow(0 0 7px rgba(56,189,248,.18));
}
.title-accent {
    color: #38BDF8;
    font-size: 1.15em;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border: 1px solid transparent;
    transition: all .2s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    border-color: rgba(56,189,248,.28);
    background: rgba(56,189,248,.08);
}
</style>
"""

if "<style>" in s:
    s = s.replace("<style>", "<style>\n", 1)
    # Chen CSS rieng ngay sau style goc
    marker = "</style>"
    pos = s.find(marker)
    if pos >= 0:
        s = s[:pos] + "</style>\n" + style + s[pos + len(marker):]
else:
    raise SystemExit("Khong tim thay the style trong app; dung lai de tranh sua sai.")

app.write_text(s, encoding="utf-8")
print("Da cap nhat icon SVG.")
print("Ban sao luu:", backup)
