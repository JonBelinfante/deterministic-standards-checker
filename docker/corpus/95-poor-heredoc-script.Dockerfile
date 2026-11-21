# syntax=docker/dockerfile:1
# corpus: POOR - a shell script written as a RUN here-document, with branches and loops, instead of a script file; size: medium; origin: authored for this corpus
# Problems: floating major tag, no set -e (failures are ignored), a loop and branches in RUN, unpinned installs, no cleanup, root, shell-form CMD.
FROM python:3

RUN <<EOF
apt-get update
apt-get install -y curl git
for pkg in requests flask gunicorn; do
  if pip install $pkg; then
    echo "installed $pkg"
  else
    echo "failed $pkg"
  fi
done
mkdir -p /app/logs
chmod 777 /app/logs
EOF

COPY . /app
WORKDIR /app

CMD gunicorn -b 0.0.0.0:8000 app:app
