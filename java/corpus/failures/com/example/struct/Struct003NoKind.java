// A library that adds up the prices of a basket. It does not say what kind of file it is.

package com.example.struct;

import java.util.List;

/**
 * Adds up prices.
 */
public final class Struct003NoKind {

  /**
   * Adds up a list of prices.
   *
   * @param prices the prices in cents
   * @return the sum of the prices in cents
   */
  public static int sumPrices(List<Integer> prices) {
    int sum = 0;
    for (int price : prices) {
      sum += price;
    }
    return sum;
  }
}
