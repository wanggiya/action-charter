FROM python:3.11-slim
LABEL org.actioncharter.worker.protocol="sandbox-python-v1"
RUN mkdir -p /inputs /scratch
COPY collect.py /collect.py
USER 65534:65534
WORKDIR /scratch
ENTRYPOINT ["/usr/local/bin/python", "-I", "-B", "-"]
