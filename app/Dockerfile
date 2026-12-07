# Stage 1 runs the tests: a failing test fails the build, so an untested image cannot be pushed.
FROM python:3.13-alpine AS test
WORKDIR /src
COPY app.py test_app.py ./
RUN python -m unittest -v

# Stage 2 is what ships: one file, non-root, nothing written to disk.
FROM python:3.13-alpine AS runtime
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    PORT=8080 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
RUN addgroup -S -g 10001 app && adduser -S -u 10001 -G app app
WORKDIR /app
COPY --from=test /src/app.py ./app.py
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD ["python", "-c", "import os,sys,urllib.request as u; sys.exit(0 if u.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8080')+'/healthz', timeout=2).status == 200 else 1)"]
CMD ["python", "app.py"]
