import hashlib

import streamlit as st

from estimator import (
    EVIDENCE_UPLIFTS,
    ROLE_ANCHORS_LPA,
    estimate_after_improvements,
    estimate_compensation,
    recommend_improvements,
    skills_for_role,
)
from resume_processor import ResumeProcessingError, ResumeProfile, process_resume


def update_skills_for_role() -> None:
    role = st.session_state["role"]
    allowed_skills = set(skills_for_role(role))
    st.session_state["skills"] = [
        skill
        for skill in st.session_state.get("skills", [])
        if skill in allowed_skills
    ]


st.set_page_config(page_title="Profile Worth", page_icon="📊", layout="centered")
st.title("Profile Worth")
st.caption("Upload a resume to extract profile details and estimate a compensation range.")
st.info(
    "PDF and DOCX files are processed by this app and are not sent to external APIs. "
    "Scanned PDFs use local OCR. Detected details are suggestions; review them before "
    "estimating."
)

uploaded_file = st.file_uploader(
    "Upload your resume",
    type=["pdf", "docx"],
    max_upload_size=10,
    help="PDF or DOCX, up to 10 MB.",
)
upload_fingerprint = (
    hashlib.sha256(uploaded_file.getvalue()).hexdigest()
    if uploaded_file is not None
    else None
)
if upload_fingerprint != st.session_state.get("processed_resume_fingerprint"):
    st.session_state["resume_profile"] = None

if st.button("Process resume", type="primary"):
    if uploaded_file is None:
        st.error("Choose a PDF or DOCX resume first.")
    else:
        try:
            with st.spinner("Extracting resume text..."):
                profile = process_resume(uploaded_file.name, uploaded_file.getvalue())
        except ResumeProcessingError as exc:
            st.error(str(exc))
        else:
            st.session_state["resume_profile"] = profile
            st.session_state["processed_resume_fingerprint"] = upload_fingerprint
            st.session_state["role"] = (
                profile.role if profile.role in ROLE_ANCHORS_LPA else "Other"
            )
            st.session_state["years_experience"] = (
                profile.years_experience
                if profile.years_experience is not None
                else 4
            )
            st.session_state["location"] = (
                profile.location
                if profile.location
                else "Other Indian city"
            )
            st.session_state["skills"] = list(profile.skills)
            for key in EVIDENCE_UPLIFTS:
                st.session_state[f"evidence_{key}"] = key in profile.evidence

profile: ResumeProfile | None = st.session_state.get("resume_profile")
if profile is None:
    st.info("Upload and process a resume to continue.")
else:
    if profile.source_format == "PDF" and profile.ocr_pages == 0:
        st.success(
            "Resume text extracted successfully. This PDF already contains readable "
            "text, so OCR was not needed. Review the detected values below."
        )
    elif profile.source_format == "PDF":
        st.success(
            f"Resume text extracted successfully. OCR read "
            f"{profile.ocr_pages} scanned PDF page(s). Review the detected values below."
        )
    else:
        st.success(
            "Resume text extracted successfully from the DOCX file. "
            "OCR was not needed. Review the detected values below."
        )
    with st.expander("Review extracted resume text"):
        st.text(profile.text)

    role = st.selectbox(
        "Role family",
        options=list(ROLE_ANCHORS_LPA),
        key="role",
        on_change=update_skills_for_role,
    )

    with st.form("compensation_estimate"):
        years_experience = st.number_input(
            "Years of relevant experience",
            min_value=0,
            max_value=50,
            step=1,
            key="years_experience",
        )
        location = st.selectbox(
            "Primary work location",
            options=[
                "Bengaluru",
                "Delhi NCR",
                "Mumbai",
                "Hyderabad",
                "Pune",
                "Chennai",
                "Other Indian city",
            ],
            key="location",
        )
        with st.expander("Optional details to refine the estimate"):
            skills = st.multiselect(
                "Relevant skills",
                options=skills_for_role(role),
                help=(
                    "Choose skills you can demonstrate. Skills recognized in your "
                    "resume are preselected; you can add or remove any option."
                ),
                key="skills",
            )
            st.markdown("Profile evidence detected in your resume")
            evidence = {
                key
                for key, (label, _) in EVIDENCE_UPLIFTS.items()
                if st.checkbox(label, key=f"evidence_{key}")
            }
        submitted = st.form_submit_button(
            "Estimate my range",
            type="primary",
            width="stretch",
        )

    if submitted:
        current = estimate_compensation(
            role=role,
            years_experience=int(years_experience),
            location=location,
            skills=set(skills),
            evidence=evidence,
        )
        improvements = recommend_improvements(role, set(skills), evidence)
        projected, uplift = estimate_after_improvements(current, improvements)

        st.divider()
        st.subheader("Your indicative package range")
        st.metric(
            "Estimated current range",
            f"₹{current.low:.1f}–₹{current.high:.1f} LPA",
            help="The midpoint uses a role anchor, experience, location, skills, and profile evidence.",
        )
        st.caption(f"Estimated midpoint: ₹{current.midpoint:.1f} LPA")

        st.subheader("Potential after improvements")
        st.metric(
            "Modeled range",
            f"₹{projected.low:.1f}–₹{projected.high:.1f} LPA",
            delta=f"+{uplift:.0%} scenario uplift",
            help="A capped scenario based on listed recommendations, not a prediction or guarantee.",
        )
        st.caption(
            f"Modeled midpoint: ₹{projected.midpoint:.1f} LPA. "
            "Actual offers vary with employer, role scope, interview performance, and market conditions."
        )

        st.subheader("Improvement points")
        if improvements:
            for item in improvements:
                st.markdown(f"- **{item.title}:** {item.detail}")
        else:
            st.success(
                "All tracked profile signals are selected. Consider validating your target "
                "role and compensation against current job postings."
            )

        st.caption(
            "Method: illustrative role-family anchors for a 4-year experience reference, "
            "a capped experience factor, a modest metro adjustment, and optional "
            "skill/evidence signals. The scenario uplift is capped at 25%."
        )
