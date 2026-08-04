import streamlit as st
import google.generativeai as genai
from pypdf import PdfReader
import json

# --- Page Configuration ---
st.set_page_config(
    page_title="Smart ATS Resume Optimizer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Smart AI Resume & ATS Optimizer")
st.write("Upload your resume and paste a job description to check your ATS compatibility score.")

# --- Sidebar: API Configuration ---
st.sidebar.header("⚙️ Configuration")
api_key = st.sidebar.text_input("Enter Gemini API Key:", type="password")

st.sidebar.markdown("""
---
### 💡 How to get an API Key:
1. Visit [Google AI Studio](https://aistudio.google.com/).
2. Click **Get API Key**.
3. Paste your key in the box above.
""")

# --- Helper Function: Extract Text from PDF ---
def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    extracted_text = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            extracted_text += text + "\n"
    return extracted_text

# --- Main Layout ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Job Description")
    job_description = st.text_area(
        "Paste the Job Description (JD) here:", 
        height=250, 
        placeholder="Paste full job description..."
    )

with col2:
    st.subheader("2. Upload Resume")
    uploaded_file = st.file_uploader("Upload your Resume (PDF format):", type=["pdf"])

# --- Analyze Action ---
st.markdown("---")
analyze_button = st.button("🚀 Analyze Resume against Job Description", type="primary", use_container_width=True)

if analyze_button:
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar.")
    elif not job_description.strip():
        st.warning("Please paste a Job Description.")
    elif uploaded_file is None:
        st.warning("Please upload a PDF resume.")
    else:
        with st.spinner("Analyzing resume..."):
            try:
                # Extract text
                resume_text = extract_pdf_text(uploaded_file)
                
                # Configure Gemini API
                genai.configure(api_key=api_key)

                prompt = f"""
                You are an expert ATS reviewer. Analyze this Resume against the Job Description.

                Job Description:
                {job_description}

                Resume Text:
                {resume_text}

                Return response strictly as a JSON object:
                {{
                  "ats_score": 75,
                  "summary": "Short 2-3 sentence summary of the candidate match.",
                  "missing_keywords": ["Keyword1", "Keyword2"],
                  "matching_skills": ["Skill1", "Skill2"],
                  "improvements": ["Tip 1", "Tip 2", "Tip 3"]
                }}
                """

                # Call Model using legacy/standard SDK
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(
                    prompt,
                    generation_config={"response_mime_type": "application/json"}
                )

                result = json.loads(response.text)

                # Render Results
                st.success("Analysis Complete!")
                st.header("📊 Evaluation Results")

                score_col, summary_col = st.columns([1, 2])
                with score_col:
                    st.metric(label="ATS Match Score", value=f"{result.get('ats_score', 0)} / 100")
                with summary_col:
                    st.subheader("Match Overview")
                    st.write(result.get("summary", "N/A"))

                st.markdown("---")

                kw_col1, kw_col2 = st.columns(2)
                with kw_col1:
                    st.subheader("❌ Missing Keywords")
                    for kw in result.get("missing_keywords", []):
                        st.write(f"- 🔴 **{kw}**")

                with kw_col2:
                    st.subheader("✅ Matching Keywords")
                    for kw in result.get("matching_skills", []):
                        st.write(f"- 🟢 **{kw}**")

                st.markdown("---")

                st.subheader("💡 Suggested Improvements")
                for idx, item in enumerate(result.get("improvements", []), 1):
                    st.write(f"**{idx}.** {item}")

            except Exception as e:
                st.error(f"An error occurred during analysis: {e}")
