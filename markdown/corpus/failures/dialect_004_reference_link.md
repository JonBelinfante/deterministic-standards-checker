# Weather station

A small weather station that records temperature, humidity and pressure
every five minutes and shows them on a web page.

## Hardware

The station runs on a [single-board computer][board] with a
[combined sensor][sensor] on its pins. Any board with an I2C bus will do.

## Software

- Install the logger from the `logger` folder.
- Install the web page from the `web` folder.
- Set the station's name in `station.toml`.

[board]: https://example.com/boards/model-3
[sensor]: https://example.com/sensors/bme280
