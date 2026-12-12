# Rahul-s-LAB

A complete, working lab solution implemented as a **Task Tracker CLI**.

## Features
- Add tasks
- List tasks
- Mark tasks as complete
- Delete tasks
- JSON file persistence

## Quickstart
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e . pytest
```

Run commands:
```bash
labtracker add "Write the complete code"
labtracker list
labtracker done 1
labtracker delete 1
```

Use a custom database file:
```bash
labtracker --db ./my_tasks.json add "Sample"
```

## Test
```bash
pytest
```
