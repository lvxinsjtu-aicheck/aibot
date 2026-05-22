FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        git \
        openssh-server \
        curl \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /var/run/sshd

EXPOSE 22

WORKDIR /workspace
