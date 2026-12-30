// java-kind: library
// A library with a boolean result compared with true by ==.

package com.example.flow;

import java.util.List;

/**
 * Describes the stock of a shop.
 */
public final class Flow004BooleanComparedWithTrue {

  /**
   * Says whether a list of items on the shelf is empty.
   *
   * @param items the items on the shelf
   * @return a sentence about the stock
   */
  public static String describeStock(List<String> items) {
    if (items.isEmpty() == true) {
      return "out of stock";
    }
    return "in stock";
  }
}
