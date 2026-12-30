// java-kind: library
// A library with a number in code that has no name.

package com.example.num;

/**
 * Works out the price of an order.
 */
public final class Num001UnnamedNumber {

  /**
   * Works out the price of a number of items, with a discount for a large order.
   *
   * @param quantity the number of items
   * @param unitCents the price of one item in cents
   * @return the price in cents
   */
  public static int calculateTotal(int quantity, int unitCents) {
    int total = quantity * unitCents;
    if (quantity > 10) {
      return total - total / 10;
    }
    return total;
  }

  /**
   * Works out the refund for items that come back.
   *
   * @param returned the number of items returned
   * @param unitCents the price of one item in cents
   * @return the refund in cents
   */
  public static int calculateRefund(int returned, int unitCents) {
    return returned * unitCents;
  }
}
