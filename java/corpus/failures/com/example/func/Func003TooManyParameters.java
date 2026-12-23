// java-kind: library
// A library with a method that takes six parameters.

package com.example.func;

/**
 * Describes orders in one sentence.
 */
public final class Func003TooManyParameters {

  /**
   * Describes an order in one sentence.
   *
   * @param customer the name of the customer
   * @param product the name of the product
   * @param quantity the number of items
   * @param priceCents the price of one item in cents
   * @param currency the code of the currency
   * @param note a note for the kitchen or the packer
   * @return the sentence
   */
  public static String describeOrder(String customer, String product, int quantity,
      int priceCents, String currency, String note) {
    return customer + " ordered " + quantity + " x " + product + " at " + priceCents
        + " " + currency + " (" + note + ")";
  }
}
