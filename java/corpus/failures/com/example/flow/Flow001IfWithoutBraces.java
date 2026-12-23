// java-kind: library
// A library with an if statement whose body has no braces.

package com.example.flow;

/**
 * Keeps quantities within a limit.
 */
public final class Flow001IfWithoutBraces {

  /**
   * Cuts a quantity down to a maximum.
   *
   * @param quantity the quantity asked for
   * @param maximum the largest quantity allowed
   * @return the quantity, or the maximum if the quantity is larger
   */
  public static int limitQuantity(int quantity, int maximum) {
    if (quantity > maximum)
      return maximum;
    return quantity;
  }
}
