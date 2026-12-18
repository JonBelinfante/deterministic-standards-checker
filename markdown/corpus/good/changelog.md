# Changelog

All notable changes to the backup scheduler are listed here, newest first.
Version numbers follow semantic versioning.

## Version 2.1.0, 2 December 2026

### Added

- A `--dry-run` option that lists what a backup would copy.
- Support for weekly schedules on a named weekday.

### Fixed

- A backup that started at midnight was sometimes logged under the
  previous day.

## Version 2.0.0, 4 November 2026

### Changed

- The configuration file moved from `backup.ini` to `backup.toml`.
  Convert an old file with this command:

  ```bash
  backup-scheduler convert backup.ini
  ```

### Removed

- The `--quiet` option. Use `--log-level error` instead.

## Version 1.4.2, 12 September 2026

### Fixed

- Paths with spaces in them are now quoted in the log.

See the [release page](https://example.com/backup-scheduler/releases) for
the downloads of each version.
