# Restore a backup

Follow these steps to restore the database from last night's backup.

1. Stop the service.

   The service must be stopped first, or it may write to the database
   while the restore is running.

2. Copy the backup into place:

   ```bash
   cp /var/backups/app/latest.db /var/lib/app/app.db
   ```

3. Start the service again and check the log.

## What the backup holds

- The database, with every table.

  The search index is not in the backup. The service rebuilds it when it
  starts, which can take a few minutes on a large database.

- The uploaded files, under these folders:

  - `uploads/images`, for pictures.

    Pictures larger than 20 MB are kept only for 30 days, so an old
    backup may not have all of them.

  - `uploads/documents`, for everything else.

## When to ask for help

If the service does not start after a restore, send the last fifty lines
of its log to the operations team.
