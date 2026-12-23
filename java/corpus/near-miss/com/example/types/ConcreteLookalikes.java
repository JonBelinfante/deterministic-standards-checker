// java-kind: library
// A library with type names that look like a collection fault and are not one.

package com.example.types;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Counts hits, and counts the kinds of values in a settings map.
 */
public final class ConcreteLookalikes {

  private final ConcurrentHashMap<String, Integer> hits = new ConcurrentHashMap<>();
  private final LinkedList names = new LinkedList("first", new LinkedList("second", null));

  /**
   * Counts one hit for a key.
   *
   * @param key the key that was hit
   * @return the number of hits of the key so far
   */
  public int countHit(String key) {
    return hits.merge(key, 1, Integer::sum);
  }

  /**
   * Counts the names that are held.
   *
   * @return the number of names
   */
  public int countNames() {
    return names.countItems();
  }

  /**
   * Gives the name at the head of the list.
   *
   * @return the first name
   */
  public String getFirstName() {
    return names.getHead();
  }

  /**
   * Counts how many values of each type a settings map holds.
   *
   * @param settings the settings, with values of any type
   * @return the number of values for each simple type name
   */
  public static Map<String, Integer> countKinds(Map<String, ?> settings) {
    Map<String, Integer> kinds = new HashMap<>();
    for (Object value : settings.values()) {
      kinds.merge(value.getClass().getSimpleName(), 1, Integer::sum);
    }
    return kinds;
  }

  /** A list of names that this file keeps for itself, not the one of the JDK. */
  private static final class LinkedList {

    private final String head;
    private final LinkedList tail;

    LinkedList(String head, LinkedList tail) {
      this.head = head;
      this.tail = tail;
    }

    int countItems() {
      return tail == null ? 1 : 1 + tail.countItems();
    }

    String getHead() {
      return head;
    }
  }
}
