find . -type f |
  sort -rn |
  awk 'NR <= 3'
