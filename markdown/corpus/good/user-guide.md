# Notebook sync user guide

Notebook sync copies your notes between a laptop and a phone. This guide
shows how to pair the two devices, choose what to sync and fix common
problems.

## Pair your devices

1. Open the app on the laptop and choose **Settings**, then **Pairing**.
2. Open the app on the phone and scan the code the laptop shows.
3. Wait for both devices to say *Paired*.

![The pairing screen with a code in the middle](images/pairing.png)

## Choose what to sync

By default every notebook is synced. To sync only some of them:

- Open **Settings** and then **Notebooks**.
- Clear the box next to each notebook you want to keep on one device.

### Large attachments

Attachments over 50 MB are synced only on Wi-Fi. To change the limit,
edit the setting in the configuration file:

```toml
[sync]
max_mobile_attachment_mb = 50
```

## Fix common problems

### The phone says it is offline

Check that both devices are on the same network, then restart the app on
the phone.

### A note shows two versions

The note was changed on both devices before they synced. Open the note,
keep the version you want and delete the other.

## Get more help

Read the answers to common questions at <https://example.com/notebook-sync/faq>,
or write to the [support team](https://example.com/notebook-sync/support).
