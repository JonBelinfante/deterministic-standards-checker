// java-kind: library
// A library with a line of code that was commented out.

package com.example.cmt;

import java.util.List;

/**
 * Adds up prices.
 */
public final class Cmt001CommentedOutCode {

  private Cmt001CommentedOutCode() {
  }

  /**
   * Calculates the total of a list of prices.
   *
   * @param prices the prices, in cents
   * @return the sum of the prices
   */
  public static int calculateTotal(List<Integer> prices) {
    int total = 0;
    for (int price : prices) {
      total += price;
    }
    // System.out.println("total " + total);
    return total;
  }
}
