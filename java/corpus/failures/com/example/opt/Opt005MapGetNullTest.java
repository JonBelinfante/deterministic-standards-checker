// java-kind: library
// A library that tests a stock map with get and a comparison with null in one expression.

package com.example.opt;

import java.util.Map;

/**
 * Asks questions about the stock of a shop.
 */
public final class Opt005MapGetNullTest {

  private Opt005MapGetNullTest() {
  }

  /**
   * Tests whether the stock holds an item.
   *
   * @param stock the number in stock, by item name
   * @param item the name of the item
   * @return true if the stock has an entry for the item
   */
  public static boolean hasStock(Map<String, Integer> stock, String item) {
    return stock.get(item) != null;
  }
}
