// java-kind: library
// A library with an arrow switch statement of returns that ends its method.

package com.example.idiom;

/**
 * Writes quantities in words.
 */
public final class Idiom002SwitchOfReturns {

  /**
   * Gives the word for a small quantity.
   *
   * @param quantity the quantity: 0, 1 or 2
   * @return the word for the quantity
   */
  public static String describeQuantity(int quantity) {
    switch (quantity) {
      case 0 -> {
        return "none";
      }
      case 1 -> {
        return "one";
      }
      case 2 -> {
        return "two";
      }
      default -> throw new IllegalArgumentException("Unsupported quantity: " + quantity);
    }
  }
}
