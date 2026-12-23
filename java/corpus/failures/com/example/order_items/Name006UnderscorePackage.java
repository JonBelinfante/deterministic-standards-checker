// java-kind: library
// A library in a package whose name has an underscore.

package com.example.order_items;

/**
 * Describes one line of an order.
 */
public final class Name006UnderscorePackage {

  /**
   * Describes a line of an order in one sentence.
   *
   * @param product the name of the product
   * @param quantity the number of items
   * @return the sentence, such as "3 x tea"
   */
  public static String describeLine(String product, int quantity) {
    return quantity + " x " + product;
  }

  /**
   * Tells whether a line holds more than one item.
   *
   * @param quantity the number of items
   * @return true when there are two or more
   */
  public static boolean isBulk(int quantity) {
    return quantity > 1;
  }
}
