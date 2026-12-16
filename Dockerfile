# syntax=docker/dockerfile:1
# ---- Build stage: compile/validate only, nothing extra ships ----
FROM python:3.12-alpine AS build
WORKDIR /build
COPY app/app.py .
RUN python -m py_compile app.py

# ---- Runtime stage: minimal, non-root, no shell tools needed ----
FROM python:3.12-alpine
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
WORKDIR /app
COPY --from=build /build/app.py .
USER appuser
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8080/health || exit 1
CMD ["python", "app.py"]
