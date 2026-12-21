# Docker Compose standard

<!-- toc -->

- [What every compose file must do](#what-every-compose-file-must-do)
- [Definitions](#definitions)
  - [DNS label name](#dns-label-name)
  - [Complete file and component](#complete-file-and-component)
- [1. What good looks like](#1-what-good-looks-like)
  - [1.1 Small: one service](#11-small-one-service)
  - [1.2 Medium: web, api and database](#12-medium-web-api-and-database)
  - [1.3 Large: proxy, web, api, worker, migration job, database and cache](#13-large-proxy-web-api-worker-migration-job-database-and-cache)
  - [1.4 Components: development and production overrides](#14-components-development-and-production-overrides)
  - [1.5 What bad looks like](#15-what-bad-looks-like)
- [2. Structure (STRUCT rules)](#2-structure-struct-rules)
- [3. Service definitions (SERVICE rules)](#3-service-definitions-service-rules)
- [4. Networks (NETWORK rules)](#4-networks-network-rules)
- [5. Volumes (VOLUME rules)](#5-volumes-volume-rules)
- [6. Secrets (SECRET rules) — PRIORITY](#6-secrets-secret-rules--priority)
- [7. Naming conventions (NAMING rules)](#7-naming-conventions-naming-rules)
- [8. Environment variables and injection (ENV rules)](#8-environment-variables-and-injection-env-rules)
- [9. Configs (CONFIG rules)](#9-configs-config-rules)
- [10. Layout (LAYOUT rules)](#10-layout-layout-rules)
- [Principles](#principles)
- [Version history](#version-history)

<!-- tocstop -->

Status: **version 1**, implemented (the checker builds all 43 rules, 20 November 2026; decisions 002 to 014 agreed). Owner and approver: Jon Belinfante. **Approved by Jon Belinfante on 28 November 2026.**

Principles are defined in [docs/deterministic-standards-constitution.md](../../docs/deterministic-standards-constitution.md): P1 Fail predictably, P2 Explicit over implicit, P3 Readable by the next person, P4 Consistent across the codebase, P5 Simple over clever, P6 Local and self-contained, P7 Separate configuration from code, P8 Observable.

Target platforms: Linux, macOS, Windows. Baseline: Docker Compose v2.0+ (Command Line Interface (CLI) tool, Compose Specification).

## What every compose file must do

If you read nothing else, read this. Each line is a requirement and the rules that check it.

| A compose file must | Rules |
| --- | --- |
| Say on its first line whether it is a complete file or a component, and be valid YAML | STRUCT-005, STRUCT-001 |
| Not use `include:` or `extends:`; the caller combines files | STRUCT-006 |
| Contain no anchors, aliases, merge keys or second document; write each service out in full | STRUCT-007 |
| Put the top-level sections and each service's keys in the standard order | LAYOUT-001, LAYOUT-002 |
| Be saved as UTF-8 with no byte-order mark, line feed (LF) line endings and a final newline | STRUCT-004 |
| Conform to the Compose Specification schema (a pinned version, named in the verdict); a complete file also defines `services` | STRUCT-002, STRUCT-003 |
| A complete file: have each service define either `image` OR `build` (or both) | SERVICE-001 |
| Write every `depends_on` in the long form with a `condition` of `service_started`, `service_healthy` or `service_completed_successfully` | SERVICE-006 |
| Use service names, network names, and volume names that are Domain Name System (DNS) label names (lowercase letters, digits and hyphens, 63 characters at most, starting and ending with a letter or digit; see Definitions) | SERVICE-002, NETWORK-002, VOLUME-002, SECRET-002, CONFIG-002 |
| A complete file: reference only networks, volumes, configs and secrets that are defined in the top-level sections OR marked as `external: true` | NETWORK-001, VOLUME-001, CONFIG-001, SECRET-001 |
| Give a password, key, token or credential variable a path under `/run/secrets/` as its value (a `_FILE` variable), mount that secret in the same service, and never pass a secret by a build argument, a command line or a label | SECRET-005, SECRET-007, SECRET-008 |
| Inject a user name variable as `${VAR}` from `.env`, with no literal or default | SECRET-006 |
| Name nothing `x` or `foo`, and use reverse-DNS label keys, never the reserved `com.docker.compose.*` prefix | NAMING-001, NAMING-002, NAMING-003 |
| Use `${VAR}` interpolation syntax for variable references; never hardcode environment-specific values | ENV-001, ENV-002 |
| Inject every port number, host and container side, as `${VAR}` with no default; each injected value is an integer from 1 to 65535 | ENV-005 |

**The rule tables are generated.** `make py-docs` (run from `docker-compose/`) writes each table between the `rules:begin` and `rules:end` markers from `composecheck/data/rules.json`, the same data the checker is built from. To change a rule, edit that file and run `make py-docs`. A test fails if the tables are edited by hand.

**Every rule runs on every file.** The caller cannot choose, skip or add rules, and a failure in one rule never stops another from being checked. A file passes only if no rule has a finding.

**Applicability.** A rule applies only where the file has something for it to check. A rule about `ports` has nothing to check in a file with no ports. A rule marked "in a complete file" has nothing to check in a component. Such a rule is *not applicable*. It produces no finding and cannot fail the file. The result lists it under `rulesNotApplicable`, so nothing is skipped silently. This is not a waiver. Nothing a file says can switch a rule off (F5). The only thing a file declares is what kind of file it is (STRUCT-005). The standard states the rules that follow from that kind.

## Definitions

### DNS label name

The name of a service, network, volume, secret or config must be a **DNS label name**, exactly as follows.

- 1 to 63 characters;
- only the lowercase letters `a` to `z`, the digits `0` to `9` and the hyphen `-`;
- the first and last character is a letter or a digit.

As a pattern: one lowercase letter or digit, then up to 61 lowercase letters, digits or hyphens, ending in a letter or digit. Examples that pass: `web`, `api-gateway`, `db-2`, `2fa`. Examples that fail: `Web`, `api_gateway`, `db.primary`, `-cache`, `cache-`.

Where each part comes from:

| Part | Source |
| --- | --- |
| Letters, digits and hyphen only; a digit may start the name | [Request for Comments (RFC) 1123, section 2.1](https://www.rfc-editor.org/rfc/rfc1123#section-2.1) (which relaxes [RFC 952](https://www.rfc-editor.org/rfc/rfc952)'s rule that a name starts with a letter) |
| No hyphen at the start or the end | RFC 952, kept by RFC 1123 section 2.1 |
| At most 63 characters | [RFC 1035, section 2.3.1](https://www.rfc-editor.org/rfc/rfc1035#section-2.3.1) (a label is 63 octets or fewer) |
| No underscore | Not allowed in a host name by RFC 952 and RFC 1123 |
| No dot | A dot separates labels in a DNS name, so a name with a dot is several labels, not one. |
| Lowercase only | **House rule, not in the RFCs.** DNS compares names without regard to case ([RFC 4343](https://www.rfc-editor.org/rfc/rfc4343)), so `Web` and `web` are one host. One spelling means one name for one thing (P4). |

The standard is stricter than Compose on purpose: Compose accepts more (such as underscores and capital letters). Compose uses a service name as a host name on the network, so the host name rules apply.

### Complete file and component

The checker judges one file at a time and never reads another (Product Requirements Document (PRD) section 6: no cross-file checks). Some Compose files are not meant to stand alone, such as a development override. So a file says what it is, on its first line (STRUCT-005).

- `# compose-kind: complete`: a file that can be run by itself.
- `# compose-kind: component`: a file meant to be combined with other files when the project is run. It may leave out an `image`, or refer to networks, volumes, secrets and configs that another file defines.

A rule that needs the whole project says "in a complete file" and does not apply to a component. Every other rule (names, paths, ports, environment values, secrets, labels, `depends_on` conditions) applies to both. Docker combines the files when the project is run. The checker does not combine them, and it does not check the result. The checker never infers the kind (F7).

## 1. What good looks like

Every example in this section passes every rule. They are the first candidates for the comfort corpus (`docker-compose/testdata/comfort/`). Settings that vary between machines or environments (ports, hosts, names, versions) are `${VAR}` references; the values live in a `.env` file kept outside version control. Passwords and keys are never in the compose file or in `.env`: they are Docker secrets read from files.

### 1.1 Small: one service

```yaml
# compose-kind: complete
services:
  web:
    image: nginx:1.27
    ports:
      - "${WEB_PORT}:${WEB_CONTAINER_PORT}"
    restart: unless-stopped
```

### 1.2 Medium: web, api and database

```yaml
# compose-kind: complete
# Shop: web front end, API and database.
# Settings come from .env (see .env.example). Secrets are files under ./secrets, never committed.
services:
  web:
    image: example/shop-web:${SHOP_VERSION:?SHOP_VERSION must be set}
    ports:
      - "${WEB_PORT}:${WEB_CONTAINER_PORT}"
    networks:
      - front-tier
    environment:
      API_HOST: ${API_HOST}
      API_PORT: ${API_PORT}
    labels:
      com.example.shop.tier: frontend
    depends_on:
      api:
        condition: service_healthy
    restart: unless-stopped

  api:
    image: example/shop-api:${SHOP_VERSION:?SHOP_VERSION must be set}
    networks:
      - front-tier
      - back-tier
    secrets:
      - db-password
    environment:
      DB_HOST: ${DB_HOST}
      DB_NAME: ${DB_NAME}
      DB_USER: ${DB_USER}
      DB_PASSWORD_FILE: /run/secrets/db-password
    labels:
      com.example.shop.tier: backend
    healthcheck:
      test: ["CMD", "curl", "--fail", "http://localhost:${API_PORT}/health"]
      interval: 10s
      timeout: 5s
      retries: 5
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

  db:
    image: postgres:16.4
    networks:
      - back-tier
    volumes:
      - db-data:/var/lib/postgresql/data
    secrets:
      - db-password
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD_FILE: /run/secrets/db-password
    labels:
      com.example.shop.tier: data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER} -d ${DB_NAME}"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

networks:
  front-tier:
  back-tier:
    internal: true

volumes:
  db-data:

secrets:
  db-password:
    file: ./secrets/db-password.txt
```

### 1.3 Large: proxy, web, api, worker, migration job, database and cache

Every service is written out in full: there are no anchors, aliases or merge keys (STRUCT-007), so the `logging` block is repeated.

```yaml
# compose-kind: complete
# Shop platform: reverse proxy, web, API, background worker, one-off migration, database and cache.
# Settings come from .env (see .env.example). Secrets are files under ./secrets, never committed.
services:
  proxy:
    image: nginx:1.27
    ports:
      - "${PROXY_PORT}:${PROXY_CONTAINER_PORT}"
    networks:
      - public-tier
      - app-tier
    configs:
      - source: proxy-config
        target: /etc/nginx/conf.d/default.conf
    labels:
      com.example.shop.tier: edge
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
    depends_on:
      web:
        condition: service_healthy
    restart: unless-stopped

  web:
    image: example/shop-web:${SHOP_VERSION:?SHOP_VERSION must be set}
    networks:
      - app-tier
    environment:
      API_HOST: api
      API_PORT: ${API_PORT}
    labels:
      com.example.shop.tier: frontend
    healthcheck:
      test: ["CMD", "curl", "--fail", "http://localhost:${WEB_CONTAINER_PORT}/health"]
      interval: 10s
      timeout: 5s
      retries: 5
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
    depends_on:
      api:
        condition: service_healthy
    restart: unless-stopped

  api:
    image: example/shop-api:${SHOP_VERSION:?SHOP_VERSION must be set}
    networks:
      - app-tier
      - data-tier
    volumes:
      - upload-store:/var/lib/shop/uploads
    secrets:
      - db-password
      - api-signing-key
    environment:
      DB_HOST: db
      DB_NAME: ${DB_NAME}
      DB_USER: ${DB_USER}
      DB_PASSWORD_FILE: /run/secrets/db-password
      CACHE_HOST: cache
      SIGNING_KEY_FILE: /run/secrets/api-signing-key
    labels:
      com.example.shop.tier: backend
    healthcheck:
      test: ["CMD", "curl", "--fail", "http://localhost:${API_PORT}/health"]
      interval: 10s
      timeout: 5s
      retries: 5
    deploy:
      resources:
        limits:
          cpus: "1.0"
          memory: 512M
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_healthy
      migrate:
        condition: service_completed_successfully
    restart: unless-stopped

  worker:
    image: example/shop-worker:${SHOP_VERSION:?SHOP_VERSION must be set}
    networks:
      - data-tier
    secrets:
      - db-password
    environment:
      DB_HOST: db
      DB_NAME: ${DB_NAME}
      DB_USER: ${DB_USER}
      DB_PASSWORD_FILE: /run/secrets/db-password
      CACHE_HOST: cache
    labels:
      com.example.shop.tier: backend
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_healthy
    restart: unless-stopped

  migrate:
    image: example/shop-api:${SHOP_VERSION:?SHOP_VERSION must be set}
    command: ["shop-migrate", "--apply"]
    networks:
      - data-tier
    secrets:
      - db-password
    environment:
      DB_HOST: db
      DB_NAME: ${DB_NAME}
      DB_USER: ${DB_USER}
      DB_PASSWORD_FILE: /run/secrets/db-password
    labels:
      com.example.shop.tier: backend
    depends_on:
      db:
        condition: service_healthy
    restart: "no"

  db:
    image: postgres:16.4
    networks:
      - data-tier
    volumes:
      - db-data:/var/lib/postgresql/data
    secrets:
      - db-password
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD_FILE: /run/secrets/db-password
    labels:
      com.example.shop.tier: data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER} -d ${DB_NAME}"]
      interval: 10s
      timeout: 5s
      retries: 5
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
    restart: unless-stopped

  cache:
    image: redis:7.4
    networks:
      - data-tier
    volumes:
      - cache-data:/data
    labels:
      com.example.shop.tier: data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
    restart: unless-stopped

networks:
  public-tier:
  app-tier:
    internal: true
  data-tier:
    internal: true

volumes:
  db-data:
  cache-data:
  upload-store:

configs:
  proxy-config:
    file: ./config/proxy.conf

secrets:
  db-password:
    file: ./secrets/db-password.txt
  api-signing-key:
    file: ./secrets/api-signing-key.txt
```

### 1.4 Components: development and production overrides

The base file is the medium example above (`compose.yaml`, a complete file). The two files below are components. Each declares `# compose-kind: component`. Neither repeats the `image` of `api`, because the base file gives it. Docker combines them when the project is run (`docker compose -f compose.yaml -f compose.prod.yaml up`; development loads `compose.override.yaml` automatically). The checker judges each file on its own and does not check the combination.

`compose.override.yaml` (development):

```yaml
# compose-kind: component
services:
  api:
    build:
      context: ./api
    ports:
      - "${API_DEBUG_PORT}:${API_DEBUG_CONTAINER_PORT}"
    volumes:
      - ./api/src:/app/src
    environment:
      LOG_LEVEL: debug
```

`compose.prod.yaml` (production):

```yaml
# compose-kind: component
services:
  api:
    environment:
      LOG_LEVEL: info
    deploy:
      replicas: 2
      resources:
        limits:
          cpus: "1.0"
          memory: 512M
```

`.env.example` (committed). Copy it to `.env`, which is not committed:

```text
SHOP_VERSION=1.4.0
WEB_PORT=8080
WEB_CONTAINER_PORT=8080
PROXY_PORT=8080
PROXY_CONTAINER_PORT=80
API_HOST=api
API_PORT=3000
API_DEBUG_PORT=9229
API_DEBUG_CONTAINER_PORT=9229
DB_HOST=db
DB_NAME=shop
DB_USER=shop_app
```

### 1.5 What bad looks like

One file that breaks a rule on most lines. The comments name the rule each line fails (they are for this document; the checker reports findings itself).

```yaml
# (no compose-kind line)                # STRUCT-005: the first line must declare complete or component
services:
  Web_App:                              # SERVICE-002: not RFC 1123 (capital letters, underscore)
    container_name: web
    deploy:
      replicas: 3                       # SERVICE-003: a fixed container name cannot be replicated
    ports:
      - "8080:80"                       # ENV-005: both ports hardcoded
      - "${API_PORT:-3000}:3000"        # ENV-005: a default hardcodes the port; container port hardcoded
    environment:
      - DB_PASSWORD=hunter2             # SECRET-005: password in the compose file
      - API_KEY=EXAMPLE-NOT-A-REAL-KEY     # SECRET-005: key in the compose file
      - POSTGRES_USER=admin             # SECRET-006: literal user name
    depends_on:
      foo:
        condition: started              # SERVICE-006: not one of the three legal values
    networks:
      - backend                         # NETWORK-001: not defined below
    labels:
      tier: web                         # NAMING-002: not reverse-DNS
      com.docker.compose.custom: "1"    # NAMING-003: reserved prefix
    volumes:
      - /srv/data:/data                 # VOLUME-005: absolute bind mount
  foo:                                  # NAMING-001: placeholder name; SERVICE-001: no image or build
    restart: always
```

## 2. Structure (STRUCT rules)

Ensure the compose file parses correctly, says what kind of file it is, and (for a complete file) has the required top-level structure.

<!-- rules:begin STRUCT -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| STRUCT-001 | The file must be valid YAML. | No other rule can judge a file that cannot be read. Parseable YAML is the foundation. | Correct the YAML syntax error at the reported line and column. | P1, P4 |
| STRUCT-002 | Every file, complete or component, must conform to the Compose Specification schema, the version pinned in the checker and named in the verdict header. A scalar that is a bare `${VAR}` reference is accepted wherever the schema expects a number, an integer or a boolean. | The Compose Specification is the authoritative schema. Checking against a pinned copy gives the same answer on every machine and a line and column for every finding. | Correct the key or value at the reported line and column so that it matches the Compose Specification. | P1, P2 |
| STRUCT-003 | In a complete file, the `services:` key must be present and define at least one service. | A compose file without services is incomplete. At least one service must be defined. | Add a `services:` section with at least one service definition. | P1, P2 |
| STRUCT-004 | UTF-8, no byte-order mark, LF line endings, and the file ends with a newline. | Mixed endings and missing final newlines create noisy diffs, and a byte-order mark can confuse tools that read the first key. One form gives the same bytes on every machine and lets the checker give the same answer everywhere. | Save the file as UTF-8 with LF line endings and no byte-order mark, ending with a newline. | P4 |
| STRUCT-005 | The first line of the file declares `# compose-kind: complete` or `# compose-kind: component`. A complete file can be run by itself. A component is meant to be combined with other files (for example an override) and may be incomplete on its own. The checker never infers the kind (F7); a file is a component only if it says so. | Whether a file stands alone decides which rules apply: a component may leave out an image, or refer to a network that another file defines. Guessing from the content is unreliable, so the file says. | Add `# compose-kind: complete` or `# compose-kind: component` as the first line. | P2 |
| STRUCT-006 | No file uses `include:` (top level) or `extends:` (in a service). Files are combined by the caller, not by the file. | Both make a file depend on another file the checker is not given. One way to combine files, chosen by the caller, keeps each file readable on its own. | Delete `include:` or `extends:` and list the files when the project is run (`docker compose -f base.yaml -f override.yaml up`). | P5, P6 |
| STRUCT-007 | The file has no anchor (`&name`), alias (`*name`), merge key (`<<`) or second YAML document. Each service is written out where it is read; nothing is resolved by reference. | A reader sees a service exactly as it runs, and the checker never resolves references. The cost is repetition, for example the same healthcheck written in each service. | Write the shared block out in each service, and delete the anchor, alias, `<<` key or extra document. | P3, P5 |
<!-- rules:end STRUCT -->

## 3. Service definitions (SERVICE rules)

Ensure each service is complete and internally consistent.

<!-- rules:begin SERVICE -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| SERVICE-001 | In a complete file, each service must define either `image` attribute or `build` section (or both). A component may leave them to the file it is combined with. | A service must specify what container to run. Ambiguity is not allowed. | Add `image: example/myapp` or add a `build:` section with the Dockerfile path. | P2 |
| SERVICE-002 | Service names must be DNS label names: 1 to 63 characters, only lowercase letters a to z, digits and hyphen, starting and ending with a letter or digit (RFC 1123 section 2.1, RFC 1035 section 2.3.1; lowercase is a house rule). | Service names become host names in Docker networks, so the host name rules apply. This keeps them portable and gives each service one spelling. | Rename the service using lowercase alphanumeric and hyphens: web, api-gateway, db-primary (not Web, API_GATEWAY, db.primary). | P3, P4 |
| SERVICE-003 | If `container_name` is specified, it starts with a letter or digit and has only letters, digits, `_`, `.` and `-`, and the service must not be replicated (`deploy.replicas` is 1 or absent). | Docker does not allow multiple containers with the same name. Specifying a fixed name prevents scaling. | Remove `container_name` if you need multiple replicas, or remove `deploy.replicas`. | P1, P2 |
| SERVICE-004 | If `build.context` is specified, it must be a relative path (e.g., ./app, not /absolute/path). | Absolute paths break portability across machines and CI environments. | Change build: { context: /app } to build: { context: ./app }. | P6 |
| SERVICE-005 | If both `build.dockerfile` and `build.dockerfile_inline` are specified, error (mutually exclusive). | Docker does not allow both. Choose one: either a Dockerfile file or inline content. | Remove either `dockerfile:` or `dockerfile_inline:`. | P1 |
| SERVICE-006 | Every `depends_on` entry uses the long form, with a `condition` that is exactly one of `service_started`, `service_healthy` or `service_completed_successfully`. The short list form is not used. A dependency named with `service_healthy` that is defined in the same file must define a `healthcheck`. | The short form silently means `service_started`, which only waits for the process to exist, not for it to be ready. A fixed set of values, always written out, makes the start order readable and the same everywhere. | Change depends_on: [db] to depends_on: { db: { condition: service_healthy } }, and give db a healthcheck. | P1, P2, P4 |
<!-- rules:end SERVICE -->

## 4. Networks (NETWORK rules)

Ensure networks are declared and referenced correctly.

<!-- rules:begin NETWORK -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| NETWORK-001 | In a complete file, if a service references a network by name in `networks:`, that network must be defined in top-level `networks:` OR marked as `name: <external-name>` with `external: true`. A component may refer to names that another file defines. | Undefined network references are errors. All networks must be explicit or external. | Add the network to top-level `networks:` section, or mark it as external. | P2 |
| NETWORK-002 | Network names must be DNS label names (1 to 63 characters, only lowercase letters a to z, digits and hyphen, starting and ending with a letter or digit). | One naming form for every named thing in the file, so a reader never has to guess the spelling. | Rename the network: front-tier, back-tier (not Front_Tier, BACK.TIER). | P3, P4 |
| NETWORK-003 | Do not use the reserved prefix `com.docker.compose.*` in network labels. | Docker reserves this prefix. User-defined labels must use their own namespace. | Use reverse-DNS notation: com.example.app.network instead of com.docker.compose.custom. | P2 |
<!-- rules:end NETWORK -->

## 5. Volumes (VOLUME rules)

Ensure volumes are declared and referenced correctly.

<!-- rules:begin VOLUME -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| VOLUME-001 | In a complete file, if a service mounts a named volume (e.g., volumes: [db-data:/var/lib/data]), that volume must be defined in top-level `volumes:` OR marked as `external: true`. A component may refer to names that another file defines. | Undefined volume references are errors. | Add the volume to top-level `volumes:` section. | P2 |
| VOLUME-002 | Named volume names must be DNS label names (1 to 63 characters, only lowercase letters a to z, digits and hyphen, starting and ending with a letter or digit). | Volume names become Docker volume identifiers. Consistency across platforms. | Rename: db-data, cache-store (not db_data, CacheStore). | P3, P4 |
| VOLUME-003 | Do not use `com.docker.compose.*` in volume labels. | Reserved prefix; use your own namespace. | Use reverse-DNS: com.example.persistence.tier. | P2 |
| VOLUME-004 | If a volume is `external: true`, it must not also carry `driver`, `driver_opts` or `labels`. | An external volume already exists. Settings in this file are ignored, and they mislead a reader into thinking they apply. | Remove `driver`, `driver_opts` and `labels`; keep only `external: true` and `name:`. | P1 |
| VOLUME-005 | A mount whose source is a path (it starts with `/`, `~` or `.`) is a bind mount, in short or long syntax. Its source must be relative: it starts with `./` or `../`. For example ./data:/var/data passes; /home/user/data:/var/data fails. | Portability. Absolute paths break when moving files or running in CI. | Change /home/user/data:/var/data to ./data:/var/data. | P6 |
<!-- rules:end VOLUME -->

## 6. Secrets (SECRET rules) — PRIORITY

Ensure secrets are used for sensitive data and never hardcoded.

<!-- rules:begin SECRET -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| SECRET-001 | In a complete file, if a service references a secret by name in `secrets:`, that secret must be defined in top-level `secrets:` OR marked as `external: true`. A component may refer to names that another file defines. | Undefined secret references are errors. | Add the secret to top-level `secrets:` section. | P2 |
| SECRET-002 | Secret names must be DNS label names (1 to 63 characters, only lowercase letters a to z, digits and hyphen, starting and ending with a letter or digit). | Consistency and predictability. | Rename: db-password, api-key (not db_password, API_KEY). | P3, P4 |
| SECRET-003 | Exactly one of `file` or `environment` must be specified for a secret (no `content` for secrets). | A secret comes from one source only. | Remove conflicting attributes. | P1 |
| SECRET-004 | If `file:` is specified, the path must be relative. | Portability. Absolute paths break when moving files. | Change /etc/secret to ./secrets/db-password. | P6 |
| SECRET-005 | A variable in `environment:` whose name has the word PASSWORD, PASSWD, SECRET, TOKEN, KEY, CREDENTIAL, CREDENTIALS or PRIVATE as one of its `_`-separated parts (for example `DB_PASSWORD`, `API_KEY`, `SSH_PRIVATE_KEY`), in any letter case, has as its value a path under `/run/secrets/` (for example `POSTGRES_PASSWORD_FILE: /run/secrets/db-password`). A literal, any `${VAR}` reference and a variable listed without a value are reported. The name is only how the checker decides the variable is sensitive; the verdict is on the value. The file named by `env_file:` is not read. | A secret in a compose file is in version control; a secret in `.env` or the host environment is inherited by every process and shown by `docker inspect`. A file under `/run/secrets/` is mounted read-only into that container only. | Define a top-level `secrets:` entry with `file:`, list it under the service's `secrets:`, and point the `_FILE` variable at `/run/secrets/NAME`. | P1, P2, P7 |
| SECRET-006 | A variable in `environment:` whose name is `USER`, `USERNAME` or ends in `_USER` or `_USERNAME` (for example `POSTGRES_USER`) gets a bare `${VAR}` or `${VAR:?message}` with no default, or is listed without a value. | A user name is configuration that differs between environments, and a hardcoded one is a hint to an attacker. It is injected, like a password. | Change `POSTGRES_USER: admin` to `POSTGRES_USER: ${DB_USER}` and set `DB_USER` in `.env`. | P2, P7 |
| SECRET-007 | A secret is not passed by `build.args` (a sensitive name, whatever its value), by a `NAME=value` or `--name=value` word of `command`, `entrypoint` or `healthcheck.test` whose name is sensitive and whose value is not a path under `/run/secrets/`, or by a label key. A name whose last `_`, `-` or `.` part is FILE, PATH or DIR says where something is and is not judged. A value in a separate word is not judged. | A build argument is kept in the image history, a command line is shown by `ps` and `docker inspect`, and a label is shown to anyone who can list containers. | Mount a secret and pass its path (`--password-file=/run/secrets/db-password`), or have the program read the file itself. For a build, use a build secret. | P1, P7 |
| SECRET-008 | In a complete file, an `environment:` value that is a path under `/run/secrets/` is mounted by the same service's `secrets:`: by its short name, by `source` in the long form, or by `target` (a relative target is under `/run/secrets/`; an absolute one is used as written). | A path to a secret the service does not mount points at nothing, and the service fails when it starts. | Add the secret to the service's `secrets:`, or correct the path. | P1, P2 |
<!-- rules:end SECRET -->

Worked examples for SECRET-005 to SECRET-008. The checker decides a variable is sensitive from its name and judges its value.

**Example FAIL:**
```yaml
services:
  db:
    environment:
      DATABASE_PASSWORD: super_secret_123      # SECRET-005: literal value
      API_KEY: ${API_KEY:-sk-1234567890}       # SECRET-005: a default is a literal
      POSTGRES_USER: admin                     # SECRET-006: literal user name
      DB_PASSWORD: ${DB_PASSWORD}              # SECRET-005: a reference is not a secret file
      TOKEN_FILE: /run/secrets/token           # SECRET-008: the service does not mount `token`
    command: ["app", "--api-key=abc"]          # SECRET-007: secret on the command line
```

**Example PASS:**
```yaml
services:
  db:
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db-password   # a path under /run/secrets/
      POSTGRES_USER: ${DB_USER}                # injected from .env
    secrets:
      - db-password
secrets:
  db-password:
    file: ./secrets/db-password.txt
```

## 7. Naming conventions (NAMING rules)

Ensure consistent, predictable identifiers.

<!-- rules:begin NAMING -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| NAMING-001 | The name of a service, network, volume, secret or config is not a single character and is not a placeholder word: `foo`, `bar`, `baz`, `test`, `tmp`, `temp`, `thing`, `stuff`, `misc`, `example` or `sample`. | A name like `x` or `foo` tells the next reader nothing about what the thing is. Judging whether a name says the thing's role is left to review. This rule catches only the names that plainly say nothing. | Rename it to say what it is, such as `cache` or `db-data`. | P3 |
| NAMING-002 | Every label key of a service, network or volume has at least three dot-separated parts, and each part is a DNS label name (lowercase letters, digits and hyphen, starting and ending with a letter or digit, no underscore). For example com.example.app.tier passes; tier and app.tier fail. | Namespace isolation. A key with three or more parts names a domain and a purpose, so projects do not collide. | Change tier: frontend to com.example.app.tier: frontend. | P4, P6 |
| NAMING-003 | A service's label key must not begin with `com.docker.compose.`, the prefix Docker reserves. Network and volume labels are covered by NETWORK-003 and VOLUME-003. | Reserved by Docker. Use your own namespace. | Use reverse-DNS: com.mycompany.app.tier. | P2 |
<!-- rules:end NAMING -->

## 8. Environment variables and injection (ENV rules)

Ensure environment variables use valid syntax and sensitive data is injected.

<!-- rules:begin ENV -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| ENV-001 | Environment variable interpolation must use valid syntax: ${VAR}, ${VAR:-default}, ${VAR:?error}, ${VAR:+replacement}. | Invalid syntax is unpredictable and hard to debug. | Use correct interpolation: ${DB_HOST} not $DB_HOST or {DB_HOST}. | P2 |
| ENV-002 | An `environment` variable whose name ends `_HOST`, `_HOSTNAME`, `_NAME`, `_URL` or `_VERSION` has a bare `${VAR}` reference as its value, not a literal. For a `_HOST` or `_HOSTNAME` variable, the name of a service defined in the same file is also accepted. Port numbers are covered by ENV-005. | Configuration varies across environments. Hardcoding breaks portability. | Change - DB_HOST=db.internal.example.com to - DB_HOST=${DB_HOST} and provide DB_HOST via .env. | P7 |
| ENV-003 | If `env_file:` is specified, the file path must be relative. | Portability. Absolute paths break when moving files. | Change env_file: /home/app/.env to env_file: .env. | P6 |
| ENV-004 | `environment:` is written as a mapping (key: value pairs), not as a list. | Mapping syntax is clearer and easier to maintain. | Convert environment: [DB_HOST=localhost] to environment: { DB_HOST: localhost }. | P3 |
| ENV-005 | Every port number is a bare `${VAR}` reference, on both the host and the container side: in `ports` (short and long syntax), in `expose`, and in any `environment` key ending `_PORT`. No literal port and no default (`${VAR:-8080}`). The value injected for each such variable must be a whole number from 1 to 65535. The values are read from the env file the caller gives with `--env-file`; a variable with no value in that file fails. | A port is configuration that differs between machines and environments, and a default hides a missing setting. A value that is not an integer only fails when the container starts. | Change - "8080:80" to - "${WEB_PORT}:${WEB_CONTAINER_PORT}" and set WEB_PORT=8080 and WEB_CONTAINER_PORT=80 in .env. | P1, P2, P7 |
<!-- rules:end ENV -->

## 9. Configs (CONFIG rules)

Ensure configs are declared and referenced correctly.

<!-- rules:begin CONFIG -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| CONFIG-001 | In a complete file, if a service references a config by name, that config must be defined in top-level `configs:` OR marked as `external: true`. A component may refer to names that another file defines. | Undefined config references are errors. | Add the config to top-level `configs:` section. | P2 |
| CONFIG-002 | Config names must be DNS label names (1 to 63 characters, only lowercase letters a to z, digits and hyphen, starting and ending with a letter or digit). | Consistency. | Rename: app-config, nginx-config (not app_config, APP_CONFIG). | P3, P4 |
| CONFIG-003 | Exactly one of `file`, `environment`, or `content` must be specified for a config. | A config comes from one source only. | Remove conflicting attributes. | P1 |
| CONFIG-004 | If `file:` is specified, the path must be relative. | Portability. | Change /etc/config.yaml to ./config/app-config.yaml. | P6 |
<!-- rules:end CONFIG -->

## 10. Layout (LAYOUT rules)

One canonical order, so every file reads the same way (PRD section 14: the house structure is a canonical layout imposed for consistency). Docker does not care about order.

<!-- rules:begin LAYOUT -->
| ID | Rule | Why | How to fix | Principle |
| --- | --- | --- | --- | --- |
| LAYOUT-001 | The top-level keys that are present appear in this order: `services`, `networks`, `volumes`, `configs`, `secrets`. Keys starting `x-` come before `services`. | One order means a reader always finds the same section in the same place, and two files are easy to compare. | Move the top-level sections into the order services, networks, volumes, configs, secrets. | P3, P4 |
| LAYOUT-002 | Within a service, the keys that are present appear in this order: `image`, `build`, `container_name`, `command`, `entrypoint`, `ports`, `expose`, `networks`, `volumes`, `configs`, `secrets`, `env_file`, `environment`, `labels`, `healthcheck`, `deploy`, `logging`, `depends_on`, `restart`. A key not in this list may appear anywhere. | One order means every service reads the same way: what runs, how it is reached, what it holds, then how it behaves and starts. | Reorder the service's keys to follow the list. | P3, P4 |
<!-- rules:end LAYOUT -->

---

## Principles

Each rule is grounded in one or more of the eight principles.

- **P1:** Fail predictably — clear pass/fail, no ambiguity
- **P2:** Explicit over implicit — spell out what you mean
- **P3:** Readable by the next person — clarity in naming and structure
- **P4:** Consistent across the codebase — same patterns, same rules everywhere
- **P5:** Simple over clever — straightforward, not tricky
- **P6:** Local and self-contained — all dependencies visible
- **P7:** Separate configuration from code — `${VAR}` not hardcoding
- **P8:** Observable — every run leaves a trail (via Docker's logging)

---

## Version history

- **Approved** (28 November 2026): Jon Belinfante approved version 1 of the standard, with all 43 rules. No rule text changed.
- **Secrets management** (20 November 2026, before the first release; decision 014): SECRET-005 now requires a path under `/run/secrets/`. The checker reports a bare `${VAR}`, `${VAR:?msg}` or no value. New SECRET-007 bans a secret passed by build argument, command line or label. New SECRET-008 requires that a `/run/secrets/` path is mounted by the same service. 43 rules in 9 families: SECRET is now 8. The rules that would read alias and merge-key sections report them.
- **Version 1** (draft, 17 November 2026): Initial standard. 41 rules (43 after the secrets management revision below) in 9 families: STRUCT (7), LAYOUT (2), SERVICE (6), NETWORK (3), VOLUME (5), SECRET (6), CONFIG (4), NAMING (3), ENV (5). Baseline: Docker Compose v2.0+, Compose Specification. Security-first: SECRET-005 is priority. Each file is judged on its own, as a complete file or a component. Shared verdict contract with Bash checker. Needs only the interpreter: the Compose Specification schema is built into the checker.
- **Revision of version 1** (15 November 2026, draft): NAMING-002 and NAMING-003 were given mechanical tests. NAMING-003 is limited to service labels. SECRET-005 ignores letter case. VOLUME-005 defines a bind mount. ENV-005 reads its values from the env file given to the checker. STRUCT-002 validates against the pinned Compose Specification schema, not Docker (decision 002). Decisions 002 to 007 are in `docs/decisions/`.
- **Implementation** (16 November 2026): the checker implements all 41 rules. The comfort corpus (the examples of section 1) passes every rule. The checker's line coverage is 100 per cent. No change to the rule texts.
- **Fourth revision** (15 November 2026, draft): to meet PRD section 14, STRUCT-007 bans anchors, aliases, merge keys and extra documents (the large example is written out in full), and LAYOUT-001 and LAYOUT-002 fix the order of top-level sections and of service keys. 41 rules in 9 families.
- **Third revision** (15 November 2026, draft): ENV-002 is limited to `environment` variables with a defined list of name endings, and image versions are dropped. SERVICE-003 defines a container name. ENV-004 is a rule, not a preference.
- **Second revision** (15 November 2026, draft): the Docker dependency is dropped (decisions 002, 003). STRUCT-002 validates every file against a pinned copy of the Compose Specification schema built into the checker. It now applies to components too.
