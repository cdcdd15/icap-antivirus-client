ARG CLAMAV_IMAGE
FROM ${CLAMAV_IMAGE} AS scanner

FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        c-icap=1:0.5.10-6.1+b2 \
        libc-icap-mod-virus-scan=1:0.5.7-1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=scanner /etc/passwd /tmp/scanner-passwd
RUN gid="$(awk -F: '$1 == "clamav" {print $4}' /tmp/scanner-passwd)" \
    && test -n "$gid" \
    && if ! getent group "$gid" >/dev/null; then groupadd --gid "$gid" icap-spool; fi \
    && getent group "$gid" | cut -d: -f1 > /etc/c-icap/spool-group \
    && rm /tmp/scanner-passwd

COPY --chmod=755 icap-entrypoint icap-healthcheck /usr/local/bin/
COPY avscan.conf /etc/c-icap/avscan.conf
ENTRYPOINT ["/usr/local/bin/icap-entrypoint"]
