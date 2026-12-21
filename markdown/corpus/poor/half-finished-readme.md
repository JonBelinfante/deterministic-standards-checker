# webhook-relay

<!-- TODO: add badges once the build is set up -->

webhook-relay passes webhooks from a code host on to a server on your own
machine, so you can test a webhook handler without a public address.

## Configuration

To do.

## Install

    pip install webhook-relay

## Usage

![](docs/demo.gif)

Start the relay and point it at your local server:

```bash
webhook-relay --forward-to localhost:8000
```

| Flag | Meaning |
| --- | --- |
| `--forward-to` | Where to send each webhook |
| `--port` | The port to listen on |

## Configuration

The relay reads `relay.toml` from the current folder if it is there.
