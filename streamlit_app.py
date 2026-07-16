import requests
import streamlit as st


st.set_page_config(
    page_title="AI Resume Reviewer",
    page_icon="📄",
    layout="wide",
)

BACKEND_URL = st.secrets.get("BACKEND_URL", "").rstrip("/")


st.title("AI Resume Reviewer")
st.write(
    "Paste your resume to receive a score, mistakes, improvement suggestions, "
    "and an improved version."
)

resume_text = st.text_area(
    "Paste your resume",
    height=450,
    placeholder="Paste your complete resume here...",
)

if st.button("Review Resume", type="primary"):
    if not resume_text.strip():
        st.warning("Please paste your resume.")
    elif not BACKEND_URL:
        st.error("BACKEND_URL is not configured.")
    else:
        with st.spinner("Reviewing your resume..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/review-resume",
                    json={"resume_text": resume_text.strip()},
                    timeout=180,
                )

                if response.status_code == 200:
                    data = response.json()

                    st.success("Resume review completed.")
                    st.markdown(data.get("review", "No review was returned."))

                    with st.expander("Technical details"):
                        st.write("Model:", data.get("model", "Unknown"))
                        st.json(data.get("usage") or {})

                else:
                    try:
                        error = response.json()
                    except ValueError:
                        error = response.text

                    st.error(f"Backend error {response.status_code}")
                    st.write(error)

            except requests.exceptions.Timeout:
                st.error("The Railway backend took too long to respond. Try again.")

            except requests.exceptions.ConnectionError:
                st.error(
                    "Could not connect to Railway. Check your BACKEND_URL "
                    "and Railway deployment."
                )

            except Exception as error:
                st.error(f"Unexpected error: {error}")