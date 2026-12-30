// java-kind: library
// A library with a method whose name starts with a noun, not a verb.

package com.example.name;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * A basket of items for an order.
 */
public final class Name011NounMethod {

  private final List<String> items = new ArrayList<>();

  /**
   * Adds an item to the basket.
   *
   * @param item the name of the item
   */
  public void addItem(String item) {
    items.add(item);
  }

  /**
   * Gives the number of times an item is in the basket.
   *
   * @param item the name of the item
   * @return the number of times it was added
   */
  public int itemCount(String item) {
    return Collections.frequency(items, item);
  }
}
