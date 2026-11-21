# corpus: NEAR-MISS (expected PASS) FROM scratch with a static binary; origin: authored for this corpus
FROM scratch

COPY --chmod=0755 app /app

USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["/app"]
