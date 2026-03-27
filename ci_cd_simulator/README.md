# CI/CD Simulator

This project is a small Python and Streamlit application that simulates the core ideas of a CI/CD tool for a university data structures workshop.

## Features

- Fixed execution agents stored in a Python list to act as the array.
- Build job queue implemented with a queue structure.
- Deployment history stored in a Python list used as a stack.
- Real-time system logs stored in a Python list.
- Pipeline stages represented with a custom singly linked list.
- Streamlit dashboard to create jobs, process jobs, deploy versions, and trigger emergency rollback.

## Project Structure

```text
ci_cd_simulator/
├── app.py
├── core.py
├── requirements.txt
└── README.md
```

## Data Structure Mapping

- Array: fixed agent list with `Ubuntu`, `Windows`, `macOS`, and `Alpine`.
- Queue: build jobs wait in line until an agent is available.
- Stack: deployed versions are pushed and popped for rollback.
- Native Python list: logs grow dynamically and can be filtered in the UI.
- Singly linked list: pipeline stages are connected in order.

## Run Locally

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the Streamlit application:

```bash
streamlit run app.py
```

3. Open the local URL shown by Streamlit in your browser.

## Classroom Notes

- The project keeps all data in memory.
- The logic is synchronous and local.
- No database, external API, threads, async processing, or deployment is used.
- State is preserved while Streamlit is running through `st.session_state`.
