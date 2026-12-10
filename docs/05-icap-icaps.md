# ICAP & ICAPS

ICAP (Internet Content Adaptation Protocol) is an application-layer protocol defined in RFC 3507, commonly used to delegate content inspection, antivirus scanning and content adaptation to external services.

ICAPS is the commonly used designation for ICAP communication secured through TLS.

![ICAP and ICAPS protocol stacks](assets/svg/01-icap-icaps.svg)

| Characteristic | ICAP | ICAPS |
|---|---|---|
| URI scheme | `icap://` | `icaps://` (vendor convention) |
| Typical port | 1344 | 11344, vendor-dependent |
| Transport | TCP | TLS over TCP |
| Encryption | No | Yes |
| Certificate validation | No | Yes |
| Java networking | Socket | SSLSocket |
| ICAP methods | Same | Same |
| Response codes | Same | Same |
| Implementation | P3 | P5 |

ICAPS does not introduce a different antivirus protocol. The same ICAP messages are transmitted through a secure connection.

Neither requires an HTTP or HTTPS connection. HTTP message encapsulation is nevertheless part of standard content-bearing ICAP messages.

For our implementation, TLS must be externally configurable, with certificate-chain validation, hostname verification and no automatic fallback to unencrypted TCP. The precise secure URI scheme and port depend on the server implementation.
