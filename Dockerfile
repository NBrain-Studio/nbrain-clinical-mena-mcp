FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir .
LABEL org.opencontainers.image.source="https://github.com/NBrain-Studio/nbrain-clinical-mena-mcp"
LABEL org.opencontainers.image.description="NBrain Clinical LOINC/FHIR, MENA Geodesy/Cadastre & Telecom E.164 MCP Server"
LABEL org.opencontainers.image.licenses="MIT"
ENTRYPOINT ["nbrain-clinical-mena-mcp"]
