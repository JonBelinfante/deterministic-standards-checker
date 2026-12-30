// java-kind: library
// A library with a parameter named in snake case.

package com.example.name;

/**
 * Works out the cost of an order.
 */
public final class Name003SnakeCaseParameter {

  /**
   * Works out the cost of a number of items at one price.
   *
   * @param unit_price the price of one item in cents
   * @param quantity the number of items
   * @return the cost in cents
   */
  public static int calculateCost(int unit_price, int quantity) {
    return unit_price * quantity;
  }

  /**
   * Works out the cost of one item after a discount.
   *
   * @param unitPrice the price of one item in cents
   * @param discount the discount in cents
   * @return the price to pay in cents, never below zero
   */
  public static int calculateNet(int unitPrice, int discount) {
    return Math.max(0, unitPrice - discount);
  }
}
