import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="HireLens AI", layout="wide")

# ------------------------------
# Session Defaults
# ------------------------------
if "page" not in st.session_state:
    st.session_state.page = "home"

if "selected_job" not in st.session_state:
    st.session_state.selected_job = None

st.title("🚀 HireLens Platform")

# ------------------------------
# Modern Card CSS
# ------------------------------
st.markdown("""
<style>
.job-card {
    background-color: #111827;
    padding: 20px;
    border-radius: 15px;
    margin-bottom: 20px;
    border: 1px solid #1f2937;
}

.job-title {
    font-size: 22px;
    font-weight: 600;
    color: white;
}

.company-name {
    color: #9CA3AF;
    margin-bottom: 8px;
}

.salary-badge {
    background-color: #065f46;
    color: #10b981;
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# ===============================
# 📌 DASHBOARD
# ===============================
if st.session_state.page == "home":

    st.markdown("### Choose an option")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔍 Explore Jobs"):
            st.session_state.page = "explore"
            st.rerun()

    with col2:
        if st.button("📄 AI Resume Matcher"):
            st.session_state.page = "matcher"
            st.rerun()


# ===============================
# 📌 EXPLORE JOBS PAGE
# ===============================
elif st.session_state.page == "explore":

    # ------------------------------
    # If a job is selected → Show details
    # ------------------------------
    if st.session_state.selected_job:

        job = st.session_state.selected_job

        st.subheader(job["title"])
        st.write(f"**Company:** {job['company']}")

        st.markdown("---")
        st.write("### Job Description")
        st.write(job.get("description", "No description available"))

        if job.get("redirect_url"):
            st.link_button("🚀 Apply Now", job["redirect_url"])

        if st.button("⬅ Back to Jobs"):
            st.session_state.selected_job = None
            st.rerun()

    # ------------------------------
    # Show Job List
    # ------------------------------
    else:

        st.subheader("🔍 Explore All Jobs")

        response = requests.get(f"{API_URL}/jobs")

        if response.status_code == 200:

            jobs = response.json()["jobs"]

            for job in jobs:

                description = job.get("description", "No description available")
                short_desc = description[:150] + "..." if len(description) > 150 else description

                st.markdown(f"""
                <div class="job-card">
                    <div class="job-title">{job['title']}</div>
                    <div class="company-name">{job['company']}</div>
                    <div>{short_desc}</div>
                </div>
                """, unsafe_allow_html=True)

                col1, col2 = st.columns(2)

                with col1:
                    if st.button(f"View Details - {job['job_id']}"):
                        st.session_state.selected_job = job
                        st.rerun()

                with col2:
                    if job.get("redirect_url"):
                        st.link_button("🚀 Apply", job["redirect_url"])

        if st.button("⬅ Back to Dashboard"):
            st.session_state.page = "home"
            st.rerun()


# ===============================
# 📌 AI MATCHER PAGE
# ===============================
elif st.session_state.page == "matcher":

    st.subheader("📄 Upload Resume for AI Matching")

    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

    if uploaded_file:

        response = requests.post(
            f"{API_URL}/rank-jobs-for-resume",
            files={"file": uploaded_file}
        )

        if response.status_code == 200:

            data = response.json()

            st.subheader("🎯 Top Job Matches")

            for job in data["top_matches"]:

                st.markdown("---")
                st.markdown(f"### {job['job_title']}")
                st.write(f"**Company:** {job['company']}")
                st.write(f"**Final Match Score:** {job['final_match_score']}%")

                if job["matched_skills"]:
                    st.write("✅ Matched Skills:")
                    st.write(", ".join(job["matched_skills"]))

                if job["missing_skills"]:
                    st.write("⚠ Missing Skills:")
                    st.write(", ".join(job["missing_skills"]))

                if job["improvement_advice"]:
                    st.info(job["improvement_advice"])

                if job["apply_link"]:
                    st.link_button("🚀 Apply Now", job["apply_link"])

    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "home"
        st.rerun()
