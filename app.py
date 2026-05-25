import streamlit as st
from src.llm_client import generate_test_cases
from src.prompt_builder import build_prompt
from src.llm_client import generate_test_cases
from src.parser import parse_llm_json
from src.exporter import manual_testcases_to_dataframe, dataframe_to_excel_bytes

st.set_page_config(
    page_title="AI Test Case Generator",
    page_icon="✅",
    layout="wide"
)

st.title("AI Test Case Generator")
st.write("Generate structured enterprise test cases from requirements.")

with st.form("testcase_form"):
    col1, col2 = st.columns(2)

    with col1:
        project_name = st.text_input(
            "Project / Module Name",
            value="",
            placeholder="Enter project/module name"
        )
        # requirement_id = st.text_input("Requirement ID", value="REQ-PM-001")
        domain = st.selectbox("Domain", ["Telecom", "Fintech", "Generic Web App"])

        output_format = st.selectbox(
    "Output Format",
    ["Manual", "Gherkin", "Both"]
)

    with col2:
        test_depth = st.selectbox("Test Depth", ["Basic", "Standard", "Deep"])
        provider = st.selectbox("LLM Provider", ["Ollama"])
        model = st.text_input("Ollama Model", value="llama3.2")

    requirement_text = st.text_area(
        "Requirement Text",
        height=180,
        value=""
    )

    submitted = st.form_submit_button("Generate Test Cases")

if submitted:
    if not requirement_text.strip():
        st.error("Please enter a requirement.")
    else:
        try:
            with st.spinner("Generating test cases..."):
                prompt = build_prompt(
                    project_name=project_name,
                    requirement_id=requirement_id,
                    domain=domain,
                    test_depth=test_depth,
                    requirement_text=requirement_text,
                )

                raw_response = generate_test_cases(
                    prompt=prompt,
                    provider=provider,
                    model=model,
                )

                parsed_data = parse_llm_json(raw_response)
                df = manual_testcases_to_dataframe(parsed_data)

            st.success(f"Generated {len(df)} test cases.")
            st.dataframe(df, use_container_width=True)

            excel_file = dataframe_to_excel_bytes(df)

            st.download_button(
                label="Download Excel",
                data=excel_file,
                file_name=f"{requirement_id}_test_cases.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

            with st.expander("View raw JSON"):
                st.json(parsed_data)

        except Exception as e:
            st.error(str(e))