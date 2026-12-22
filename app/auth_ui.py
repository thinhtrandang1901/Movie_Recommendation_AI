import streamlit as st
import textwrap

from auth import (
    init_database,
    register_user,
    authenticate_user,
)


def render_auth_gate():

    try:
        init_database()
    except Exception as error:
        st.error("Không thể kết nối cơ sở dữ liệu tài khoản.")
        st.exception(error)
        st.stop()

    if st.session_state.get("auth_mode") in ("account", "guest"):
        return

    # =====================================================
    # PREMIUM DARK CINEMA AUTH DESIGN
    # =====================================================
    st.markdown(
        """
        <style>
        /* Nen tong the */
        .stApp {
            background:
                radial-gradient(
                    circle at 12% 18%,
                    rgba(124,58,237,.16),
                    transparent 32%
                ),
                radial-gradient(
                    circle at 88% 80%,
                    rgba(6,182,212,.12),
                    transparent 30%
                ),
                #080D19 !important;
        }

        [data-testid="stSidebar"] {
            display: none;
        }

        header[data-testid="stHeader"] {
            background: transparent;
        }

        footer {
            visibility: hidden;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 1180px;
            padding-top: 3rem;
            padding-bottom: 2rem;
        }

        /* Hero panel */
        .cinema-hero {
            min-height: 590px;
            height: 100%;
            padding: 42px 34px;
            border-radius: 26px;
            border: 1px solid rgba(148,163,184,.15);
            background:
                linear-gradient(
                    155deg,
                    rgba(30,41,59,.92),
                    rgba(10,15,30,.98)
                );
            position: relative;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 25px 80px rgba(0,0,0,.28);
        }

        .cinema-hero:before {
            content: "";
            position: absolute;
            width: 340px;
            height: 340px;
            border-radius: 50%;
            right: -150px;
            top: -130px;
            background: rgba(139,92,246,.20);
            filter: blur(65px);
        }

        .cinema-hero:after {
            content: "";
            position: absolute;
            width: 260px;
            height: 260px;
            border-radius: 50%;
            left: -120px;
            bottom: -100px;
            background: rgba(6,182,212,.16);
            filter: blur(60px);
        }

        .hero-content,
        .hero-footer {
            position: relative;
            z-index: 1;
        }

        .brand-mark {
            width: 48px;
            height: 48px;
            border-radius: 15px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 25px;
            background: linear-gradient(
                135deg,#A78BFA,#EC4899
            );
            box-shadow: 0 8px 30px rgba(167,139,250,.25);
        }

        .brand-name {
            color: #E2E8F0;
            font-size: 12px;
            font-weight: 800;
            letter-spacing: 2.4px;
            margin-top: 15px;
        }

        .hero-eyebrow {
            display: inline-block;
            margin-top: 66px;
            padding: 7px 12px;
            border: 1px solid rgba(167,139,250,.3);
            border-radius: 30px;
            color: #C4B5FD;
            background: rgba(139,92,246,.09);
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.2px;
        }

        .hero-title {
            color: #F8FAFC;
            font-size: clamp(32px,3.2vw,46px);
            line-height: 1.15;
            font-weight: 850;
            letter-spacing: -1.5px;
            margin-top: 24px;
        }

        .hero-title span {
            background: linear-gradient(
                90deg,#C4B5FD,#F0ABFC,#67E8F9
            );
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .hero-description {
            color: #94A3B8;
            font-size: 14px;
            line-height: 1.9;
            margin-top: 20px;
            max-width: 390px;
        }

        .hero-features {
            margin-top: 36px;
            display: flex;
            flex-direction: column;
            gap: 17px;
        }

        .hero-feature {
            display: flex;
            align-items: center;
            gap: 12px;
            color: #CBD5E1;
            font-size: 13px;
        }

        .feature-icon {
            width: 30px;
            height: 30px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 10px;
            background: rgba(139,92,246,.14);
            border: 1px solid rgba(167,139,250,.15);
        }

        .hero-footer {
            color: #64748B;
            font-size: 11px;
            letter-spacing: .4px;
            border-top: 1px solid rgba(148,163,184,.12);
            padding-top: 18px;
        }

        /* Form panel */
        .auth-heading {
            color: #F8FAFC;
            font-size: 29px;
            font-weight: 800;
            letter-spacing: -.7px;
            margin-top: 9px;
        }

        .auth-caption {
            color: #94A3B8;
            font-size: 13px;
            margin-top: 7px;
            margin-bottom: 25px;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid rgba(148,163,184,.16) !important;
            border-radius: 24px !important;
            background: rgba(15,23,42,.76) !important;
            box-shadow: 0 24px 70px rgba(0,0,0,.24);
        }

        [data-testid="stTextInput"] label {
            color: #CBD5E1 !important;
            font-size: 12px !important;
            font-weight: 650 !important;
        }

        [data-testid="stTextInput"] input {
            background: rgba(15,23,42,.9) !important;
            border: 1px solid rgba(148,163,184,.22) !important;
            border-radius: 11px !important;
            color: #F8FAFC !important;
            min-height: 45px;
        }

        [data-testid="stTextInput"] input:focus {
            border-color: #A78BFA !important;
            box-shadow: 0 0 0 2px rgba(167,139,250,.13) !important;
        }

        [data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 10px;
            border-bottom: 1px solid rgba(148,163,184,.15);
        }

        [data-testid="stTabs"] button {
            color: #94A3B8;
            font-size: 13px;
            font-weight: 650;
        }

        [data-testid="stTabs"] button[aria-selected="true"] {
            color: #C4B5FD !important;
        }

        [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
            background: linear-gradient(90deg,#A78BFA,#22D3EE);
            height: 2px;
        }

        [data-testid="stFormSubmitButton"] button {
            min-height: 46px;
            border: none !important;
            border-radius: 11px !important;
            color: white !important;
            font-weight: 750 !important;
            letter-spacing: .6px;
            background: linear-gradient(
                100deg,#7C3AED,#A855F7,#0891B2
            ) !important;
            box-shadow: 0 8px 25px rgba(124,58,237,.22);
            transition: all .2s ease;
        }

        [data-testid="stFormSubmitButton"] button:hover {
            filter: brightness(1.13);
            transform: translateY(-1px);
            box-shadow: 0 10px 30px rgba(124,58,237,.32);
        }

        [data-testid="stButton"] button {
            border-radius: 11px;
            min-height: 43px;
            font-weight: 650;
        }

        .auth-security {
            color: #64748B;
            font-size: 11px;
            line-height: 1.8;
            text-align: center;
            margin-top: 20px;
        }

        .auth-divider {
            color: #64748B;
            text-align: center;
            font-size: 11px;
            margin: 15px 0;
        }

        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1rem 1rem 2rem;
            }

            .cinema-hero {
                min-height: 420px;
                padding: 28px 24px;
            }

            .hero-eyebrow {
                margin-top: 35px;
            }

            .hero-title {
                font-size: 34px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # =====================================================
    # TWO-COLUMN LAYOUT
    # =====================================================
    left, right = st.columns(
        [1.08, 0.92],
        gap="large",
        vertical_alignment="center"
    )

    with left:

        st.html(
            textwrap.dedent("""
            <div class="cinema-hero">

                <div class="hero-content">
                    <div class="brand-mark">🎬</div>

                    <div class="brand-name">
                        MOVIE RECOMMENDATION AI
                    </div>

                    <div class="hero-eyebrow">
                        YOUR PERSONAL CINEMA EXPERIENCE
                    </div>

                    <div class="hero-title">
                        Discover films.<br>
                        Find your <span>next favorite.</span>
                    </div>

                    <div class="hero-description">
                        Khám phá những bộ phim phù hợp với sở thích
                        của bạn thông qua trí tuệ nhân tạo và hệ thống
                        gợi ý phim thông minh.
                    </div>

                    <div class="hero-features">
                        <div class="hero-feature">
                            <span class="feature-icon">✦</span>
                            Gợi ý phim theo sở thích cá nhân
                        </div>

                        <div class="hero-feature">
                            <span class="feature-icon">◈</span>
                            Khám phá phim tương tự thông minh
                        </div>

                        <div class="hero-feature">
                            <span class="feature-icon">▣</span>
                            Tra cứu và khám phá thế giới điện ảnh
                        </div>
                    </div>
                </div>

                <div class="hero-footer">
                    INTELLIGENT DISCOVERY · PERSONALIZED EXPERIENCE
                </div>

            </div>
            """).strip()
        )

    with right:

        with st.container(border=True):

            st.markdown(
                """
                <div class="auth-heading">
                    Welcome back
                </div>

                <div class="auth-caption">
                    Đăng nhập hoặc tạo tài khoản để bắt đầu khám phá.
                </div>
                """,
                unsafe_allow_html=True
            )

            login_tab, register_tab = st.tabs(
                ["Đăng nhập", "Tạo tài khoản"]
            )

            # ------------------------------------------------
            # LOGIN
            # ------------------------------------------------
            with login_tab:

                with st.form("login_form", clear_on_submit=False):

                    username = st.text_input(
                        "Tên đăng nhập",
                        placeholder="Nhập tên đăng nhập",
                        key="login_username"
                    )

                    password = st.text_input(
                        "Mật khẩu",
                        type="password",
                        placeholder="Nhập mật khẩu",
                        key="login_password"
                    )

                    submitted = st.form_submit_button(
                        "ĐĂNG NHẬP VÀO HỆ THỐNG",
                        width="stretch"
                    )

                if submitted:

                    if not username.strip() or not password:
                        st.warning("Vui lòng nhập đầy đủ thông tin.")

                    else:
                        success, user = authenticate_user(
                            username,
                            password
                        )

                        if success:
                            st.session_state["auth_mode"] = "account"
                            st.session_state["auth_user"] = user
                            st.rerun()
                        else:
                            st.error(
                                "Tên đăng nhập hoặc mật khẩu không chính xác."
                            )

            # ------------------------------------------------
            # REGISTER
            # ------------------------------------------------
            with register_tab:

                with st.form("register_form", clear_on_submit=False):

                    new_username = st.text_input(
                        "Tên đăng nhập",
                        placeholder="3–30 ký tự, chữ, số hoặc _",
                        key="register_username"
                    )

                    new_password = st.text_input(
                        "Mật khẩu",
                        type="password",
                        placeholder="Tối thiểu 8 ký tự",
                        key="register_password"
                    )

                    confirm_password = st.text_input(
                        "Xác nhận mật khẩu",
                        type="password",
                        placeholder="Nhập lại mật khẩu",
                        key="register_confirm"
                    )

                    submitted_register = st.form_submit_button(
                        "TẠO TÀI KHOẢN",
                        width="stretch"
                    )

                if submitted_register:

                    if not new_username.strip() or not new_password:
                        st.warning("Vui lòng nhập đầy đủ thông tin.")

                    elif new_password != confirm_password:
                        st.error("Mật khẩu xác nhận không khớp.")

                    else:
                        success, message = register_user(
                            new_username,
                            new_password
                        )

                        if success:

                            login_success, user = authenticate_user(
                                new_username,
                                new_password
                            )

                            if login_success:
                                st.session_state["auth_mode"] = "account"
                                st.session_state["auth_user"] = user
                                st.rerun()
                            else:
                                st.success(message)
                                st.info("Vui lòng đăng nhập lại.")

                        else:
                            st.error(message)

            st.markdown(
                "<div class='auth-divider'>"
                "HOẶC TIẾP TỤC KHÔNG CẦN TÀI KHOẢN"
                "</div>",
                unsafe_allow_html=True
            )

            if st.button(
                "👤  Tiếp tục với tư cách khách",
                width="stretch",
                key="continue_as_guest"
            ):
                st.session_state["auth_mode"] = "guest"
                st.session_state["auth_user"] = None
                st.rerun()

            st.markdown(
                """
                <div class="auth-security">
                    🔒 Thông tin tài khoản được bảo vệ bằng mã hóa mật khẩu.
                    <br>
                    MOVIE RECOMMENDATION AI · © 2026
                </div>
                """,
                unsafe_allow_html=True
            )

    st.stop()
