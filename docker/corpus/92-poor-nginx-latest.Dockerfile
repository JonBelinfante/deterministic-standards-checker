# corpus: POOR - static site image; size: small; origin: authored for this corpus
# Problems: untagged base, whole build context copied in, world-writable files, root, no health check, port 80 as root.
FROM nginx

COPY . /usr/share/nginx/html
RUN chmod -R 777 /usr/share/nginx/html

EXPOSE 80
