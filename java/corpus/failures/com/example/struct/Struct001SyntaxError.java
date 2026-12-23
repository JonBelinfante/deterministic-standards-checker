// java-kind: library
// A library with a method that has no closing brace, so the file does not parse.

package com.example.struct;

/**
 * Works out the price of an item with its tax.
 */
public final class Struct001SyntaxError {

  private static final int TAX_PERCENT = 20;

  /**
   * Adds the tax to a price.
   *
   * @param price the price in cents, before tax
   * @return the price in cents, with tax
   */
  public static int calculateTotal(int price) {
    int tax = price * TAX_PERCENT / 100;
    return price + tax;

  /**
   * Gives the tax of a price.
   *
   * @param price the price in cents, before tax
   * @return the tax in cents
   */
  public static int calculateTax(int price) {
    return price * TAX_PERCENT / 100;
  }
}
