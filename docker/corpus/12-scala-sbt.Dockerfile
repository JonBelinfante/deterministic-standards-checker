# corpus: Scala service built with sbt (cached dependency layer), JRE runtime; size: large; origin: authored for this corpus
FROM sbtscala/scala-sbt:eclipse-temurin-jammy-21.0.3_9_1.10.0_3.4.2 AS deps

WORKDIR /build
COPY build.sbt ./
COPY project/build.properties project/plugins.sbt project/
RUN sbt -batch update


FROM deps AS build

COPY . .
RUN sbt -batch clean stage


FROM eclipse-temurin:21.0.3_9-jre-jammy AS runtime

LABEL org.opencontainers.image.title="events-pipeline" \
      org.opencontainers.image.source="https://example.com/events-pipeline" \
      org.opencontainers.image.licenses="Apache-2.0"

ENV JAVA_OPTS="-Xms256m -Xmx512m -XX:+ExitOnOutOfMemoryError" \
    APP_HOME=/opt/events

RUN groupadd --system --gid 10001 events \
 && useradd --system --uid 10001 --gid events --home-dir "${APP_HOME}" --no-create-home events

WORKDIR ${APP_HOME}
COPY --from=build --chown=events:events /build/target/universal/stage/ ./

USER events
EXPOSE 8081
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
  CMD ["bash", "-c", "exec 3<>/dev/tcp/127.0.0.1/8081"]
ENTRYPOINT ["/opt/events/bin/events-pipeline"]
