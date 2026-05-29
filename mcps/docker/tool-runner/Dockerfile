# Tool-runner image for security MCP services (nmap, httpx, nuclei, etc.)
# Build from repo root: docker compose -f mcp/docker-compose.yml build

FROM python:3.11-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    nmap nikto dnsutils whois curl jq ca-certificates git wget unzip perl openssl bsdmainutils procps \
    && rm -rf /var/lib/apt/lists/*

RUN git clone --depth 1 https://github.com/drwetter/testssl.sh.git /opt/testssl.sh \
    && ln -s /opt/testssl.sh/testssl.sh /usr/local/bin/testssl.sh

RUN wget -q https://github.com/projectdiscovery/httpx/releases/download/v1.6.9/httpx_1.6.9_linux_amd64.zip \
    && unzip httpx_1.6.9_linux_amd64.zip -d /usr/local/bin \
    && chmod +x /usr/local/bin/httpx && rm httpx_1.6.9_linux_amd64.zip

RUN wget -q https://github.com/projectdiscovery/nuclei/releases/download/v3.3.7/nuclei_3.3.7_linux_amd64.zip \
    && unzip nuclei_3.3.7_linux_amd64.zip -d /usr/local/bin \
    && chmod +x /usr/local/bin/nuclei && rm nuclei_3.3.7_linux_amd64.zip

RUN mkdir -p /artifacts
WORKDIR /artifacts
CMD ["sleep", "infinity"]
