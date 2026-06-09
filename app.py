import streamlit as st
from src.llm_client import generate_test_cases
from src.prompt_builder import build_prompt
from src.parser import parse_llm_json
from src.exporter import (
    manual_testcases_to_dataframe,
    dataframe_to_excel_bytes,
    format_testcases_to_text,
    format_testcases_to_text_by_case,
    split_formatted_testcases_to_cases,
    get_copy_button_html,
)

st.set_page_config(
    page_title="AI Test Case Generator",
    page_icon="✅",
    layout="wide"
)

st.title("AI Test Case Generator")
st.write("Generate structured enterprise test cases from requirements.")

# Persist the last generated result so downloads and reruns keep the output visible.
st.session_state.setdefault("parsed_data", None)
st.session_state.setdefault("test_cases_text_area", "")

# Sidebar settings for API keys / models
st.sidebar.header("API Settings")
with st.sidebar.expander("OpenAI API Configuration", expanded=False):
    st.write("Configure your OpenAI API key and model preferences.")
    st.text("Add your OpenAI API key to use your own quota instead of the built-in credits.")
    st.text_input("OpenAI API Key", key="openai_api_key", type="password")
    st.text_input("OpenAI Model", value="gpt-4o-mini", key="openai_model")

with st.sidebar.expander("Gemini API Configuration", expanded=False):
    st.write("Configure your Gemini API key and model preferences.")
    st.text_input("Gemini API Key", key="gemini_api_key", type="password")
    st.text_input("Gemini Model", value="gemini-1", key="gemini_model")

with st.sidebar.expander("Ollama Configuration", expanded=False):
    st.write("Configure Ollama model and URL (optional).")
    st.text_input("Ollama URL", value="http://localhost:11434/api/chat", key="ollama_url")
    st.text_input("Ollama Model", value="llama3.2", key="ollama_model")

with st.form("testcase_form"):
    col1, col2 = st.columns(2)

    with col1:
        project_name = st.text_input(
            "Project / Module Name",
            value="",
            placeholder="Enter project/module name"
        )
        domain = st.selectbox("Domain", ["Telecom", "Fintech", "Generic Web App"])

        output_format = st.selectbox(
            "Output Format",
            ["Manual", "Gherkin", "Both"]
        )

    with col2:
        test_depth = st.selectbox("Test Depth", ["Basic", "Standard", "Deep"])
        provider = st.selectbox("LLM Provider", ["Ollama", "OpenAI", "Gemini"])
        # pick sensible default model from sidebar settings
        default_model = (
            st.session_state.get("ollama_model")
            if provider == "Ollama"
            else st.session_state.get("openai_model")
            if provider == "OpenAI"
            else st.session_state.get("gemini_model")
        )
        model = st.text_input(f"{provider} Model", value=default_model or "", key="form_model")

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
                    domain=domain,
                    test_depth=test_depth,
                    requirement_text=requirement_text,
                )

                # determine api key based on selected provider and sidebar settings
                api_key = None
                if provider == "OpenAI":
                    api_key = st.session_state.get("openai_api_key")
                elif provider == "Gemini":
                    api_key = st.session_state.get("gemini_api_key")
                else:
                    # ensure ollama_url exists in session state
                    st.session_state.setdefault("ollama_url", st.session_state.get("ollama_url", "http://localhost:11434/api/chat"))

                raw_response = generate_test_cases(
                    prompt=prompt,
                    provider=provider,
                    model=model,
                    api_key=api_key,
                    ollama_url=st.session_state.get("ollama_url"),
                )

                parsed_data = parse_llm_json(raw_response)
                df = manual_testcases_to_dataframe(parsed_data)

            st.session_state["parsed_data"] = parsed_data

            formatted_cases = format_testcases_to_text_by_case(parsed_data.get("manual_test_cases", []))
            st.session_state["test_cases_text_area"] = "\n\n".join(formatted_cases)
            for idx, case_text in enumerate(formatted_cases, start=1):
                st.session_state.setdefault(f"test_case_{idx}", case_text)

        except Exception as e:
            st.error(str(e))

if st.session_state.get("parsed_data") is not None:
    parsed_data = st.session_state.get("parsed_data")
    df = manual_testcases_to_dataframe(parsed_data)

    st.success(f"Generated {len(df)} test cases.")
    st.dataframe(df, use_container_width=True)

    st.subheader("📝 Formatted Text Output")
    st.write("Each test case is shown in its own editable section below. Use the combined text box to edit all test cases together, then copy all or work case-by-case.")

    formatted_cases = format_testcases_to_text_by_case(parsed_data.get("manual_test_cases", []))
    case_keys = [f"test_case_{idx}" for idx in range(1, len(formatted_cases) + 1)]

    for idx, case_text in enumerate(formatted_cases, start=1):
        state_key = f"test_case_{idx}"
        st.session_state.setdefault(state_key, case_text)

    if all(key in st.session_state for key in case_keys):
        combined_value = "\n\n".join(st.session_state[key] for key in case_keys)
    else:
        combined_value = st.session_state.get("test_cases_text_area", "\n\n".join(formatted_cases))

    edited_text = st.text_area(
        "All formatted test cases",
        value=combined_value,
        height=320,
        key="test_cases_text_area"
    )

    st.components.v1.html(
        get_copy_button_html(combined_value, button_text="📋 Copy All Test Cases"),
        height=90,
    )

    if st.button("Sync individual sections from All text"):
        split_cases = split_formatted_testcases_to_cases(st.session_state["test_cases_text_area"])
        for idx, split_case in enumerate(split_cases, start=1):
            st.session_state[f"test_case_{idx}"] = split_case
        st.experimental_rerun()

    for idx in range(1, len(formatted_cases) + 1):
        case_key = f"test_case_{idx}"
        case_label = f"Test Case {idx} text"
        case_content = st.session_state.get(case_key, formatted_cases[idx - 1])
        with st.expander(f"Test Case {idx}", expanded=(idx == 1)):
            st.text_area(
                case_label,
                value=case_content,
                height=260,
                key=case_key,
            )
            st.components.v1.html(
                get_copy_button_html(case_content, button_text="📋 Copy This Test Case"),
                height=90,
            )

    excel_file = dataframe_to_excel_bytes(df)

    st.download_button(
        label="Download Excel",
        data=excel_file,
        file_name="test_cases.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    # with st.expander("View raw JSON"):
    #     st.json(parsed_data)
