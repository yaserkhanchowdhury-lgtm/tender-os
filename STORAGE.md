# Storage

Object storage target: MinIO or S3-compatible storage. Store binary files in object storage and metadata in PostgreSQL. Object keys must not expose tenant secrets. Access should use short-lived signed URLs or a controlled document service proxy.
