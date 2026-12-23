// java-kind: library
// A library with a void method that ends with return;.

package com.example.flow;

/**
 * Keeps a running total.
 */
public final class Flow006ReturnAtEndOfVoid {

  private int total;

  /**
   * Adds an amount to the total.
   *
   * @param amount the amount to add
   */
  public void addAmount(int amount) {
    total += amount;
    return;
  }

  /**
   * Gives the total so far.
   *
   * @return the total
   */
  public int getTotal() {
    return total;
  }
}
