# Connect to the test server

The test server runs a copy of the shop with fake data, so you can try a
change without touching real orders.

## Addresses

- The shop is at <https://test.example.com>.
- The admin pages are behind the [admin login](https://test.example.com/admin).
- The API answers at `https://test.example.com/api/v2`.

![The admin dashboard of the test server](https://example.com/images/test-admin.png)

## Run the shop on your own machine

Start the shop with `make run`. It listens on `http://localhost:8080`,
and the admin pages are at `http://localhost:8080/admin`.

## Point the app at the test server

Set the base address in the app's settings file:

```json
{
  "base_url": "https://test.example.com/api/v2"
}
```

Read the [API guide](https://example.com/docs/api) for the list of
calls the test server supports.
