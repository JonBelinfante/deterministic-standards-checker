# Running the tests

The tests need a local copy of the database, which the setup script
makes for you.

## First run

```
./scripts/setup-test-db
make test
```

The first run takes a few minutes while the database is filled.

## Later runs

- Run `make test` on its own.
- Run `make test-fast` to skip the slow tests.
- Run `./scripts/setup-test-db --reset` if the tests start failing after
  a change to the schema.
