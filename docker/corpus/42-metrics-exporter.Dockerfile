# corpus: Prometheus exporter run with fixed arguments; size: small; origin: authored for this corpus
FROM quay.io/prometheus/node-exporter:v1.8.1

USER nobody
EXPOSE 9100
ENTRYPOINT ["/bin/node_exporter"]
CMD ["--path.rootfs=/host", "--collector.disable-defaults", "--collector.cpu", "--collector.meminfo", "--collector.filesystem"]
