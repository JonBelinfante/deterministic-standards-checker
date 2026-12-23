// java-kind: library
// A library whose public getter hands out the list that it keeps in a field.

package com.example.imm;

import java.util.ArrayList;
import java.util.List;

/**
 * A shopping basket.
 */
public final class Imm005ReturnsFieldList {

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
   * Gets the items in the basket.
   *
   * @return the items, in the order they were added
   */
  public List<String> getItems() {
    return items;
  }
}
