FROM public.ecr.aws/lambda/python:3.14@sha256:fc4e15a5e09e2c9b6184810ea0fdc87afe1c1c734c98cbe27d739a35c3f15e7e AS base
FROM ghcr.io/astral-sh/uv:0.9.2@sha256:6dbd7c42a9088083fa79e41431a579196a189bcee3ae68ba904ac2bf77765867 AS uv
FROM base AS builder
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /build
COPY pyproject.toml uv.lock ./
RUN uv export --frozen --no-dev --group runtime --no-emit-project \
        --output-file /tmp/requirements.txt && \
    uv pip install --python /var/lang/bin/python3 --target /packages \
        --require-hashes --requirements /tmp/requirements.txt

FROM base
COPY --from=builder /packages /var/task/
COPY pyproject.toml /build/pyproject.toml
ENV AWS_EXECUTION_ENV=AWS_Lambda_python3.14 \
    COVERAGE_FILE=/tmp/coverage/.coverage \
    OTEL_SDK_DISABLED=true
WORKDIR /var/task
COPY agent_testing_demo/*.py agent_testing_demo/
ENTRYPOINT ["/var/lang/bin/python3", "-m", "coverage", "run", \
            "--rcfile=/build/pyproject.toml", "--save-signal=USR1", \
            "-m", "awslambdaric"]
CMD ["agent_testing_demo.handler.handle"]
