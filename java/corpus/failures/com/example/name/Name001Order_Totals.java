// java-kind: library
// A library whose type name has an underscore.

package com.example.name;

/**
 * Adds up the prices of the lines of an order.
 */
public final class Name001Order_Totals {

  /**
   * Adds up the prices of the lines of an order.
   *
   * @param prices the prices of the lines in cents
   * @return the sum of the prices in cents
   */
  public static int addPrices(int[] prices) {
    int sum = 0;
    for (int price : prices) {
      sum += price;
    }
    return sum;
  }

  /**
   * Finds the dearest line of an order.
   *
   * @param prices the prices of the lines in cents
   * @return the highest price, or 0 when there are no lines
   */
  public static int findDearest(int[] prices) {
    int dearest = 0;
    for (int price : prices) {
      dearest = Math.max(dearest, price);
    }
    return dearest;
  }
}
