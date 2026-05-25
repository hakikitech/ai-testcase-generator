from io import BytesIO
import pandas as pd

from src.id_generator import generate_test_case_id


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