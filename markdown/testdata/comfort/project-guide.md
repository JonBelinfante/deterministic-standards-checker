# Project guide

This guide is for anyone who wants to change the code of the weather
station logger. Read it before you open your first pull request.

## Set up

1. Clone the repository and enter its folder.
2. Create a virtual environment and install the tools:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements-dev.txt
   ```

3. Run the tests once to check that everything works.

## Make a change

- Keep each pull request to one change.
- Add a test for every fix.
- Write the changelog entry in the same pull request.

### Run the tests

```bash
.venv/bin/python -m pytest
```

A run on a laptop takes about a minute.

### Check the style

```bash
.venv/bin/ruff check src tests
```

## Ask for help

Open a discussion at <https://example.com/weather-logger/discussions>, or
read the [design notes](docs/design.md) first.

![Diagram of how a reading moves from the sensor to the log](docs/flow.png)
