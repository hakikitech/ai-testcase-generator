from src.domain_rules import DOMAIN_RULES


def build_prompt(
    project_name: str,
    requirement_id: str,
    domain: str,
    test_depth: str,
    requirement_text: str,
) -> str:
    rules = DOMAIN_RULES.get(domain, [])

    return f"""
You are a senior enterprise QA analyst.

Generate structured manual test cases from the requirement below.

Return valid JSON only. Do not include markdown.

Required JSON format:
{{
  "requirement_id": "{requirement_id}",
  "module": "{project_name}",
  "domain": "{domain}",
  "manual_test_cases": [
    {{
      "title": "Short scenario title",
      "description": "Describe what this test validates.",
      "preconditions": [
        "Required state before execution"
      ],
      "steps": [
        "Tester action 1",
        "Tester action 2",
        "Tester action 3"
      ],
      "expected_results": [
        "System response/result 1",
        "System response/result 2"
      ],
      "priority": "High",
      "scenario_type": "Positive"
    }}
  ]
}}

Rules:
- Do not generate Test Case ID. The application will generate IDs automatically as TC001, TC002, TC003.
- The JSON example only defines structure, not content.
- Do not reuse wording from the schema template.
- Generate realistic test cases based on the requirement context.
- Generate multiple scenarios where appropriate.
- Include Positive, Negative, Boundary, Validation, Integration, and Risk-based scenarios when relevant.
- Steps must contain only tester/user actions.
- Expected_results must contain system behavior, validation messages, saved values, status changes, and confirmations.
- Do not put system behavior inside steps.
- Each step should be clear, atomic, and executable by a tester.
- Avoid vague steps like "complete mandatory fields" unless the actual fields are unknown.
- Priority must be High, Medium, or Low.
- Test depth: {test_depth}.
- Apply these domain rules: {" ".join(rules)}

Before generating test cases:
1. Identify the feature type.
2. Identify the main user action.
3. Identify validations.
4. Identify business rules.
5. Identify integrations.
6. Identify edge conditions.

Requirement:
{requirement_text}
""".strip()