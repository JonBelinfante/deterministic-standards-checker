# Backing up the database

The database is backed up every night by a scheduled job. You can also
take a backup by hand before a risky change.

## Taking a backup

Run this from the project folder:

    pg_dump --format=custom --file=backup.dump orders

The file is written to the current folder. Copy it somewhere safe before
you make the change.

## Restoring a backup

```bash
pg_restore --clean --dbname=orders backup.dump
```

Restoring replaces every table, so tell the team before you start.
