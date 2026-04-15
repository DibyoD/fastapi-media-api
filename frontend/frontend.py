import streamlit as st
import requests
import base64
import urllib.parse
import os

from dotenv import load_dotenv
from rich import inspect

load_dotenv()

BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://localhost:6969")

st.set_page_config(page_title="Simple Social", layout="wide")

# Initialize session state
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None


def get_headers():
    """Get authorization headers with token"""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def login_page():
    st.set_page_config(layout="centered")

    # 🔷 Center the card
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        # 🧾 Card container
        st.markdown(
            """
            <div style="
                padding:25px;
                border-radius:15px;
                border:1px solid #eee;
                background-color:black;
                text-align:center;
            ">
                <h2 style="margin-bottom:5px;">🚀 Simple Social</h2>
                <p style="color:gray; font-size:14px;">Login or create an account</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("###")

        # 📥 Inputs
        email = st.text_input("📧 Email", placeholder="Enter your email")
        password = st.text_input("🔒 Password", type="password", placeholder="Enter password")

        st.markdown("###")

        # 🔘 Buttons
        col_btn1, col_btn2 = st.columns(2)

        # 🔐 Login
        with col_btn1:
            if st.button("Login", use_container_width=True):
                if not email or not password:
                    st.warning("Please enter email and password")
                    return

                login_data = {"email": email, "password": password}

                with st.spinner("Logging in..."):
                    response = requests.post(
                        f"{BACKEND_BASE_URL}/auth/signin",
                        json=login_data
                    )

                if response.status_code == 200:
                    token_data = response.json()
                    st.session_state.token = token_data["access_token"]

                    user_response = requests.get(
                        f"{BACKEND_BASE_URL}/user/me",
                        headers=get_headers()
                    )

                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()
                        st.success("Welcome back! 🎉")
                        st.rerun()
                    else:
                        st.error("Failed to fetch user info")
                else:
                    st.error("Invalid email or password")

        # 🆕 Signup
        with col_btn2:
            if st.button("Sign Up", use_container_width=True):
                if not email or not password:
                    st.warning("Please enter email and password")
                    return

                signup_data = {"email": email, "password": password}

                with st.spinner("Creating account..."):
                    response = requests.post(
                        f"{BACKEND_BASE_URL}/auth/signup",
                        json=signup_data
                    )

                if response.status_code in [200, 201]:
                    st.success("Account created! Now login 🚀")
                else:
                    try:
                        error_detail = response.json().get("detail", "Registration failed")
                    except:
                        error_detail = "Registration failed"
                    st.error(error_detail)


def upload_page():
    st.title("📸 Share Something")

    uploaded_file = st.file_uploader("Choose media", type=['png', 'jpg', 'jpeg', 'mp4', 'avi', 'mov', 'mkv', 'webm'])
    caption = st.text_area("Caption:", placeholder="What's on your mind?")

    if uploaded_file and st.button("Share", type="primary"):
        with st.spinner("Uploading..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            data = {"caption": caption}
            response = requests.post(f"{BACKEND_BASE_URL}/upload", files=files, data=data, headers=get_headers())

            if response.status_code == 200:
                st.success("Posted!")
                st.rerun()
            else:
                st.error("Upload failed!")


def encode_text_for_overlay(text):
    """Encode text for ImageKit overlay - base64 then URL encode"""
    if not text:
        return ""
    # Base64 encode the text
    base64_text = base64.b64encode(text.encode('utf-8')).decode('utf-8')
    # URL encode the result
    return urllib.parse.quote(base64_text)


def create_transformed_url(original_url, mode="square"):
    """
    mode:
    - 'square'  -> Instagram 1:1
    - 'portrait' -> Instagram 4:5
    """

    if not original_url:
        return original_url

    parts = original_url.split("/")
    base_url = "/".join(parts[:4])
    file_path = "/".join(parts[4:])

    # 🎯 Instagram-style transformations
    if mode == "square":
        transformation = "w-500,h-500,cm-pad_resize,bg-white"
    elif mode == "portrait":
        transformation = "w-500,h-625,cm-pad_resize,bg-white"
    else:
        transformation = ""

    if transformation:
        return f"{base_url}/tr:{transformation}/{file_path}"

    return original_url


def feed_page():
    st.title("🏠 Feed")

    response = requests.get(f"{BACKEND_BASE_URL}/feed", headers=get_headers())

    if response.status_code != 200:
        st.error("Failed to load feed")
        return

    posts = response.json()["posts"]

    if not posts:
        st.info("No posts yet! Be the first to share something 🚀")
        return

    for post in posts:
        with st.container():
            st.markdown("###")  # spacing

            # Card wrapper
            st.markdown(
                """
                <div style="
                    padding:15px;
                    border-radius:12px;
                    border:1px solid #eee;
                    margin-bottom:15px;
                    background-color:#fafafa;
                ">
                """,
                unsafe_allow_html=True
            )

            # Header row
            col1, col2 = st.columns([5, 1])

            with col1:
                st.markdown(
                    f"""
                    <div style="font-size:14px; color:gray;">
                        {post['created_at'][:10]}
                    </div>
                    <div style="font-size:18px; font-weight:600;">
                        {post.get('caption', '')}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col2:
                if post.get("is_owner", False):
                    if st.button("🗑️", key=f"delete_{post['id']}"):
                        delete_res = requests.delete(
                            f"{BACKEND_BASE_URL}/post/{post['id']}",
                            headers=get_headers()
                        )
                        if delete_res.status_code == 200:
                            st.success("Deleted")
                            st.rerun()
                        else:
                            st.error("Failed to delete")

            # Media section
            caption = post.get("caption", "")

            if post["file_type"] == "image":
                uniform_url = create_transformed_url(post["url"], mode="square")
                col_img1, col_img2, col_img3 = st.columns([1, 3, 1])

                with col_img2:
                    st.image(uniform_url, width=400)
            else:
                uniform_video_url = create_transformed_url(post["url"], mode="portrait")
                st.video(uniform_video_url)

            # Close card
            st.markdown("</div>", unsafe_allow_html=True)

def sidebar():
    user = st.session_state.user

    # 🔷 Top Branding
    st.sidebar.markdown(
        """
        <div style="text-align:center; padding:10px 0;">
            <h2 style="margin-bottom:0;">📱 Simple Social</h2>
            <p style="color:gray; font-size:12px;">Connect • Share • Explore</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.sidebar.markdown("---")

    # 👤 User Info Card
    st.sidebar.markdown(
        f"""
        <div style="
            padding:10px;
            border-radius:10px;
            background-color:black;
            margin-bottom:10px;
        ">
            <div style="font-weight:600;">👋 {user['email']}</div>
            <div style="font-size:12px; color:gray;">Logged in</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 🚀 Navigation
    st.sidebar.markdown("### Navigation")

    page = st.sidebar.radio(
        "",
        ["🏠 Feed", "📸 Upload"],
        label_visibility="collapsed"
    )

    st.sidebar.markdown("---")

    # 🔴 Logout Button (styled)
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()

    return page

# Main app logic
if st.session_state.user is None:
    login_page()
else:
    page = sidebar()

    if page == "🏠 Feed":
        feed_page()
    else:
        upload_page()
