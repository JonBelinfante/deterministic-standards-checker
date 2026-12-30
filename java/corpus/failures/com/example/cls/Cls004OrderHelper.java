// java-kind: library
// A library with a type whose name ends in Helper.

package com.example.cls;

import java.util.List;

/**
 * Works out the total of an order.
 */
public final class Cls004OrderHelper {

  /**
   * Adds up the prices of the lines of an order.
   *
   * @param prices the prices, in cents
   * @return the total price, in cents
   */
  public static int calculateTotal(List<Integer> prices) {
    int total = 0;
    for (int price : prices) {
      total += price;
    }
    return total;
  }
}
