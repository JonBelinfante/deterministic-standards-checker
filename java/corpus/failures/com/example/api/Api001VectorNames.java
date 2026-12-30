// java-kind: library
// A library that keeps names in a Vector.

package com.example.api;

import java.util.Vector;

/**
 * Keeps a list of names.
 */
public final class Api001VectorNames {

  private final Vector<String> names = new Vector<>();

  /**
   * Adds a name to the list.
   *
   * @param name the name to add
   */
  public void addName(String name) {
    names.add(name);
  }

  /**
   * Counts the names in the list.
   *
   * @return the number of names
   */
  public int countNames() {
    return names.size();
  }
}
