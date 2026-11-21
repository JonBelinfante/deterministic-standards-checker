# corpus: POOR - complex shell written inside the Dockerfile instead of a script; size: medium; origin: authored for this corpus
# Problems: unpinned base, no non-root user, a script built with echo, branches and a loop inside RUN, shell-form CMD.
FROM ubuntu:latest

RUN apt-get update && apt-get install -y curl gzip cron
RUN echo '#!/bin/bash' > /rotate.sh && \
    echo 'for f in /logs/*.log; do' >> /rotate.sh && \
    echo '  if [ -f "$f" ]; then' >> /rotate.sh && \
    echo '    age=$(( ( $(date +%s) - $(stat -c %Y "$f") ) / 86400 ))' >> /rotate.sh && \
    echo '    if [ $age -gt 14 ]; then gzip "$f"; fi' >> /rotate.sh && \
    echo '  fi' >> /rotate.sh && \
    echo 'done' >> /rotate.sh && \
    chmod 777 /rotate.sh

CMD /rotate.sh && cron -f
