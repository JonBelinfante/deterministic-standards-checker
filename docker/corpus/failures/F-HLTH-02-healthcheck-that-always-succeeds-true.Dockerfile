# syntax=docker/dockerfile:1
# corpus: FAIL (HLTH) derived from 08-ruby-rails: `HEALTHCHECK` that always succeeds (`|| true`); origin: authored for this corpus
ARG RUBY_VERSION=3.3.3

FROM ruby:${RUBY_VERSION}-slim-bookworm AS base

ENV RAILS_ENV=production \
    BUNDLE_DEPLOYMENT=1 \
    BUNDLE_WITHOUT="development:test" \
    BUNDLE_PATH=/usr/local/bundle

WORKDIR /rails

RUN apt-get update -qq \
 && apt-get install -y --no-install-recommends curl libjemalloc2 libvips postgresql-client \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives


FROM base AS build

RUN apt-get update -qq \
 && apt-get install -y --no-install-recommends build-essential git libpq-dev pkg-config \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives

COPY Gemfile Gemfile.lock ./
RUN --mount=type=cache,target=/root/.bundle/cache \
    bundle install \
 && rm -rf "${BUNDLE_PATH}"/ruby/*/cache "${BUNDLE_PATH}"/ruby/*/bundler/gems/*/.git

COPY . .
RUN bundle exec bootsnap precompile app/ lib/
RUN SECRET_KEY_BASE_DUMMY=1 ./bin/rails assets:precompile


FROM base AS runtime

COPY --from=build "${BUNDLE_PATH}" "${BUNDLE_PATH}"
COPY --from=build /rails /rails

RUN groupadd --system --gid 1000 rails \
 && useradd rails --uid 1000 --gid 1000 --create-home --shell /bin/bash \
 && chown -R rails:rails db log storage tmp

USER 1000:1000

ENTRYPOINT ["/rails/bin/docker-entrypoint"]
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s \
  CMD curl --fail --silent http://127.0.0.1:3000/up || true
CMD ["./bin/rails", "server", "-b", "0.0.0.0"]
