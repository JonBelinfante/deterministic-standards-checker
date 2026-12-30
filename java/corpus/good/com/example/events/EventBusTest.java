// java-kind: test
// Tests of EventBus: delivery to a subscriber of the right type, and no delivery to others.

package com.example.events;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

final class EventBusTest {

  private final EventBus bus = new EventBus();

  @Test
  void publish_deliversAnEventToItsSubscribers() {
    List<Object> received = new ArrayList<>();
    bus.subscribe(String.class, received::add);
    int count = bus.publish("hello");
    assertEquals(1, count);
    assertEquals(List.of("hello"), received);
  }

  @Test
  void publish_ignoresEventsOfOtherTypes() {
    List<Object> received = new ArrayList<>();
    bus.subscribe(String.class, received::add);
    int count = bus.publish(Integer.valueOf(7));
    assertEquals(0, count);
    assertEquals(List.of(), received);
  }

  @Test
  void publish_deliversToEverySubscriberOfTheType() {
    List<Object> first = new ArrayList<>();
    List<Object> second = new ArrayList<>();
    bus.subscribe(String.class, first::add);
    bus.subscribe(String.class, second::add);
    assertEquals(2, bus.publish("hello"));
  }
}
