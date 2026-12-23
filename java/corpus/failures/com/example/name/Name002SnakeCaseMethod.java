// java-kind: library
// A library with a method whose name starts with a capital letter, as in other languages.

package com.example.name;

/**
 * Works out the cost of an order.
 */
public final class Name002SnakeCaseMethod {

  /**
   * Works out the cost of a number of items at one price.
   *
   * @param unitCents the price of one item in cents
   * @param quantity the number of items
   * @return the cost in cents
   */
  public static int CalculateTotal(int unitCents, int quantity) {
    return unitCents * quantity;
  }

  /**
   * Works out the cost of one item after a discount.
   *
   * @param unitCents the price of one item in cents
   * @param discountCents the discount in cents
   * @return the price to pay in cents, never below zero
   */
  public static int calculateNet(int unitCents, int discountCents) {
    return Math.max(0, unitCents - discountCents);
  }
}
