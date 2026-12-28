// java-kind: library
// A library with a semicolon after the closing brace of a method.

package com.example.flow;

import java.util.ArrayList;
import java.util.List;

/**
 * A shopping list.
 */
public final class Flow008StraySemicolon {

  private final List<String> items = new ArrayList<>();

  /**
   * Adds an item to the list.
   *
   * @param item the item to add
   */
  public void addItem(String item) {
    items.add(item);
  };

  /**
   * Counts the items on the list.
   *
   * @return the number of items
   */
  public int countItems() {
    return items.size();
  }
}
