FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential \
       cmake \
       ninja-build \
       gdb \
       git \
       ca-certificates \
    && rm -rf /var/lib/apt/lists/*
