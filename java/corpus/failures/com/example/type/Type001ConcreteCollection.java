// java-kind: library
// A library with a field declared as ArrayList, not List.

package com.example.type;

import java.util.ArrayList;

/**
 * Keeps the names of the guests of an event.
 */
public final class Type001ConcreteCollection {

  private final ArrayList<String> names = new ArrayList<>();

  /**
   * Adds the name of a guest.
   *
   * @param name the name of the guest
   */
  public void addName(String name) {
    names.add(name);
  }

  /**
   * Counts the guests.
   *
   * @return the number of names kept
   */
  public int countNames() {
    return names.size();
  }
}
