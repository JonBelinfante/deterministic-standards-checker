# corpus: LEGACY-STYLE BAD - cron job in a container; origin: authored for this corpus
FROM ubuntu

RUN apt-get update && apt-get install -y cron curl
RUN echo "*/5 * * * * root curl -s http://app:8000/jobs/run >> /var/log/cron.log 2>&1" > /etc/cron.d/jobs
RUN chmod 0644 /etc/cron.d/jobs && touch /var/log/cron.log

CMD cron && tail -f /var/log/cron.log
