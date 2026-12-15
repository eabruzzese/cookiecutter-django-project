##
# base
#
# A base image suitable for all stages.
#
FROM ghcr.io/astral-sh/uv:0.13-python3.15-trixie-slim AS base

ARG GIT_COMMIT_HASH

ENV PATH=/opt/venv/bin:$PATH:/root/.local/bin \
    DEBIAN_FRONTEND=noninteractive \
    GIT_COMMIT_HASH=${GIT_COMMIT_HASH} \
    PYTHONFAULTHANDLER=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=random \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    PAGER=cat

WORKDIR /app

# Installs the PostgreSQL client from the PGDG repository so that its major
# version matches the server's (pg_dump refuses to dump a newer server).
RUN --mount=type=cache,target=/var/cache/apt \
    apt-get update \
 && apt-get install --assume-yes --no-install-recommends \
    ca-certificates \
    curl \
    git \
    openssh-client \
 && install -d /usr/share/postgresql-common/pgdg \
 && curl -fsSL -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc \
    "https://www.postgresql.org/media/keys/ACCC4CF8.asc" \
 && . /etc/os-release \
 && printf '%s\n' \
    "Types: deb" \
    "URIs: https://apt.postgresql.org/pub/repos/apt" \
    "Suites: ${VERSION_CODENAME}-pgdg" \
    "Components: main" \
    "Signed-By: /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc" \
    > /etc/apt/sources.list.d/pgdg.sources \
 && apt-get update \
 && apt-get install --assume-yes --no-install-recommends postgresql-client-18 \
 && apt-get purge --assume-yes --auto-remove curl \
 && rm -rf /var/lib/apt/lists/* /tmp/*


##
# deps
#
# Installs production Python dependencies (no project source) from the
# lockfile, so that images match local development exactly.
#
FROM base AS deps

COPY pyproject.toml uv.lock /app/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project


##
# dev-deps
#
# Extends deps with development and testing dependencies (no project source).
#
FROM deps AS dev-deps

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project


##
# dev
#
# An image suitable for running in development.
#
# Does not copy the application code into the image (assumes a volume mount).
#
FROM base AS dev

COPY --from=dev-deps /opt/venv /opt/venv

CMD ["./manage.py", "runserver_plus", "0.0.0.0:8000"]

EXPOSE 8000


##
# theme-build
#
# An ephemeral image for building the theme.
#
FROM node:26.15.0-trixie-slim AS theme-build

RUN npm install --global pnpm@12.29.0

# Install the theme's dependencies.
WORKDIR /build/theme
COPY ./theme/package.json ./theme/pnpm-lock.yaml ./theme/pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile

# Copy the theme source and the project (needed so that Tailwind can scan for
# its classes in the template files).
COPY ./theme/src/ ./src/
COPY ./{{ cookiecutter.package_name }}/ /build/{{ cookiecutter.package_name }}/

# Run the production theme build.
RUN pnpm run optimize

ENTRYPOINT ["pnpm", "run"]


##
# prod
#
# A production-ready image.
#
# Includes production-only dependencies and configuration.
#
FROM base AS prod
ENV UVICORN_HOST=0.0.0.0 \
    UVICORN_PORT=8000 \
    UVICORN_WORKERS=3

COPY --from=deps /opt/venv /opt/venv

# Copy the application code and configuration.
COPY ./manage.py /app/
COPY ./{{ cookiecutter.package_name }}/ /app/{{ cookiecutter.package_name }}/

# Copy the theme from the theme-build stage.
COPY --from=theme-build /build/theme/dist/css/theme.css /app/{{ cookiecutter.package_name }}/static/theme/css/

# Run collectstatic to colocate all of the required static assets. Note that we
# source the .env.example for this step, as the ./manage.py script requires that
# the settings file be valid.
COPY .env.example /tmp/.env.example
RUN ( \
  set -a \
  && . /tmp/.env.example \
  && ./manage.py collectstatic --no-input \
  && rm -f /tmp/.env.example \
)

CMD ["uvicorn", "{{ cookiecutter.package_name }}.asgi:application"]

EXPOSE 8000


##
# test
#
# An image used for testing in non-production environments (e.g., CI).
#
# Attempts to emulate the prod image as closely as possible, and includes
# dependencies required for testing.
#
FROM prod AS test

# Swap in the full dev venv, then do a fast project-only sync now that the
# source is present.
COPY --from=dev-deps /opt/venv /opt/venv
COPY pyproject.toml uv.lock /app/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked
