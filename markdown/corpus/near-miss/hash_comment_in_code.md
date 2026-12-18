# Rotate the log files

The service writes a new log file each day. This script keeps the last
two weeks and compresses the rest.

## The script

```bash
#!/usr/bin/env bash
set -euo pipefail

# Where the service writes its logs
log_dir=/var/log/orders

# Compress logs older than one day
find "$log_dir" -name '*.log' -mtime +1 -exec gzip {} +

# Delete compressed logs older than fourteen days
find "$log_dir" -name '*.log.gz' -mtime +14 -delete
```

## Run it every night

Add this line to the crontab of the service account:

```text
# m h dom mon dow command
15 2 * * * /usr/local/bin/rotate-logs
```

The first line is a comment that names the columns. Cron ignores it.
