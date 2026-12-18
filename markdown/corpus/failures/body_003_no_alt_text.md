# How orders are processed

An order passes through three services between the checkout page and
the warehouse.

## Overview

![](docs/order-flow.png)

## The services

- The checkout service takes the payment and records the order.
- The stock service reserves each item in the nearest warehouse.
- The dispatch service books a courier and emails the tracking number.

## When a step fails

Each service retries a failed step three times, then puts the order on
a queue for a person to look at.
