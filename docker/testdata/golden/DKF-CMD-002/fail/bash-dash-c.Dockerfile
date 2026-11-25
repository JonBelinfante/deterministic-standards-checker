FROM python:3.12.4-slim-bookworm
CMD ["/bin/bash", "-c", "python app.py"]
USER app
