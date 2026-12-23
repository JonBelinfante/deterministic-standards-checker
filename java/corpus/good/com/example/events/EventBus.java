// java-kind: library
// A library with a small event bus: listeners subscribe to a type and get each event of it.

package com.example.events;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

/**
 * Delivers events to the listeners that subscribed to their type.
 */
public final class EventBus {

  private final Map<Class<?>, List<Consumer<Object>>> listeners =
      new ConcurrentHashMap<>();

  /**
   * Subscribes a listener to the events of one type.
   *
   * @param type the class of the events to receive
   * @param listener what to call for each event
   */
  public void subscribe(Class<?> type, Consumer<Object> listener) {
    listeners.computeIfAbsent(type, key -> new CopyOnWriteArrayList<>()).add(listener);
  }

  /**
   * Delivers an event to the listeners of its class.
   *
   * @param event the event to deliver
   * @return how many listeners received it
   */
  public int publish(Object event) {
    List<Consumer<Object>> receivers = listeners.getOrDefault(event.getClass(), List.of());
    receivers.forEach(receiver -> receiver.accept(event));
    return receivers.size();
  }
}
