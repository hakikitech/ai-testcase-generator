from io import BytesIO
import hashlib
import json
import pandas as pd

from src.id_generator import generate_test_case_id


TEST_CASE_SEPARATOR = "\n" + "=" * 80 + "\n"


def format_testcase_to_text(case: dict, idx: int) -> str:
    tc_id = generate_test_case_id(idx)
    title = case.get("title", "")
    description = case.get("description", "")
    preconditions = case.get("preconditions", [])
    steps = case.get("steps", [])
    expected_results = case.get("expected_results", [])
    priority = case.get("priority", "")
    scenario_type = case.get("scenario_type", "")

    block = f"""Test Case ID: {tc_id}
Test Case Title: {title}

Description:
{description}
"""

    if preconditions:
        block += "\nPreconditions:\n"
        for precond in preconditions:
            block += f"• {precond}\n"
    else:
        block += "\nPreconditions:\nNone\n"

    if steps:
        block += "\nSteps:\n"
        for i, step in enumerate(steps, start=1):
            block += f"{i}. {step}\n"
    else:
        block += "\nSteps:\nNone\n"

    if expected_results:
        block += "\nExpected Results:\n"
        for i, result in enumerate(expected_results, start=1):
            block += f"{i}. {result}\n"
    else:
        block += "\nExpected Results:\nNone\n"

    block += f"\nPriority: {priority}"
    block += f"\nScenario Type: {scenario_type}\n"

    return block


def format_testcases_to_text(test_cases: list) -> str:
    """
    Format test cases into a clean, readable text format for copy-pasting.

    Args:
        test_cases: List of test case dictionaries from parsed_data["manual_test_cases"]

    Returns:
        Formatted string with all test cases
    """
    formatted_text = [format_testcase_to_text(case, idx) for idx, case in enumerate(test_cases, start=1)]
    return TEST_CASE_SEPARATOR.join(formatted_text)


def format_testcases_to_text_by_case(test_cases: list) -> list[str]:
    """Return each formatted test case as a separate text block."""
    return [format_testcase_to_text(case, idx) for idx, case in enumerate(test_cases, start=1)]


def split_formatted_testcases_to_cases(formatted_text: str) -> list[str]:
    """Split a combined formatted text block into individual test case strings."""
    cases = [case.strip() for case in formatted_text.split(TEST_CASE_SEPARATOR) if case.strip()]
    return cases


def manual_testcases_to_dataframe(data: dict) -> pd.DataFrame:
    rows = []

    for idx, case in enumerate(data.get("manual_test_cases", []), start=1):
        rows.append({
            "Test Case ID": generate_test_case_id(idx),
            "Test Case Title": case.get("title", ""),
            "Description": case.get("description", ""),
            "Preconditions": "\n".join(case.get("preconditions", [])),
            "Steps": "\n".join(
                [f"{i}. {step}" for i, step in enumerate(case.get("steps", []), start=1)]
            ),
            "Expected Results": "\n".join(
                [f"{i}. {result}" for i, result in enumerate(case.get("expected_results", []), start=1)]
            ),
            "Priority": case.get("priority", ""),
            "Scenario Type": case.get("scenario_type", ""),
        })

    return pd.DataFrame(rows)


def dataframe_to_excel_bytes(df: pd.DataFrame) -> bytes:
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Manual Test Cases")

    return output.getvalue()


def get_copy_button_html(match_hint: str, button_text: str = "📋 Copy") -> str:
    """
    Generate HTML/JavaScript for a copy-to-clipboard button.

    Args:
        match_hint: The exact text content to copy.
        button_text: Text to show on the button.

    Returns:
        HTML string with button and JavaScript
    """
    sanitized_id = hashlib.md5(match_hint.encode('utf-8')).hexdigest()[:16]
    safe_text = json.dumps(match_hint)
    callback_name = f"copyToClipboard_{sanitized_id}"
    return f"""
    <div style="margin-top: 10px; margin-bottom: 20px;">
        <button onclick="{callback_name}()" style="
            padding: 10px 20px;
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
        " onmouseover="this.style.backgroundColor='#45a049'" onmouseout="this.style.backgroundColor='#4CAF50'">
            {button_text}
        </button>
        <span id="copy_feedback_{sanitized_id}" style="margin-left: 10px; display: none; color: #4CAF50; font-weight: bold;">✓ Copied!</span>
    </div>
    <script>
        function {callback_name}() {{
            var value = {safe_text};
            if (navigator.clipboard && navigator.clipboard.writeText) {{
                navigator.clipboard.writeText(value).then(function() {{
                    var feedback = document.getElementById('copy_feedback_{sanitized_id}');
                    if (feedback) {{
                        feedback.style.display = 'inline';
                        setTimeout(function() {{ feedback.style.display = 'none'; }}, 2000);
                    }}
                }}, function(err) {{
                    console.error('Clipboard writeText failed', err);
                    alert('Failed to copy to clipboard. Please try again.');
                }});
            }} else {{
                var textArea = document.createElement('textarea');
                textArea.value = value;
                textArea.style.position = 'fixed';
                textArea.style.opacity = '0';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();
                try {{
                    document.execCommand('copy');
                    var feedback = document.getElementById('copy_feedback_{sanitized_id}');
                    if (feedback) {{
                        feedback.style.display = 'inline';
                        setTimeout(function() {{ feedback.style.display = 'none'; }}, 2000);
                    }}
                }} catch (err) {{
                    console.error('Failed to copy: ', err);
                    alert('Failed to copy to clipboard. Please try again.');
                }} finally {{
                    document.body.removeChild(textArea);
                }}
            }}
        }}
    </script>
    """
