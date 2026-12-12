# Draft AI / Tool-Use Disclosure

Date: June 26, 2026

The team used AI tools to assist with development of the course MVP and preparation of midterm materials. The team is responsible for the accuracy, safety, originality, and compliance of the final submission.

## Tools

- ChatGPT
- Codex

## Uses

- Discussing the project and clarifying requirements
- Organizing the product requirements and data-request documents
- Auditing the UI and suggesting improvements
- Generating Python and Streamlit MVP code and test cases
- Organizing documentation, the midterm report outline and draft, evidence lists, and checklists

## Verification

The team:

- Manually reviewed the project scope and the boundaries of implemented features.
- Checked that the deliverables did not present invented data, forecasts, or contributions as real.
- Ran unit tests (`python3 -m unittest discover`), compilation checks (`python3 -m py_compile ...`), and a Streamlit health check (`curl -I http://localhost:8501`).
- Searched for unintended randomly generated operational data, invented handling statuses, administrator action buttons, and personally identifying information.
- Verified that the midterm prototype did not connect to a live API, display original images, or provide a complete administrator handling workflow.

## Known limitations

AI tools can propose unnecessary features, invent data fields, expose administrative details in student views, describe simulated data as live, or overlook privacy and course requirements. UI audits, planning, tests, compilation checks, health checks, and manual document reviews help reduce these risks.

AI assistance does not replace the team's understanding, verification, or judgment. Unverified AI output is not project evidence. AI-generated work is not automatically the independent contribution of any one team member.
