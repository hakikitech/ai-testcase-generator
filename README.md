# AI Test Case Generator

Generate structured enterprise test cases from requirements using LLM-assisted QA workflows.

## v1 Goal
Convert a requirement into categorized test cases:
- Positive
- Negative
- Boundary
- Validation
- Integration
- Risk-based

## Stack
- Python
- Streamlit
- Pandas
- OpenPyXL
- OpenAI API

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py


## What we do next

After this skeleton is live, the next build step is:

**Step 12: replace the placeholder app with the actual form**
- project/module name
- requirement ID
- domain
- test depth
- requirement text
- generate button

Then we’ll wire:
- `prompt_builder.py`
- `llm_client.py`
- `parser.py`
- Excel export

## Your immediate action list

Do these in order:
1. create the folder and files
2. create the venv
3. install dependencies
4. paste the minimal `app.py`
5. test locally
6. create/push the GitHub repo
7. deploy the skeleton

