curl --fail --max-time 5 --silent "${url}"
wget --timeout=5 "${url}"
curl -fsS -m 5 "${url}"
