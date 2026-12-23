// java-kind: library
// A library whose public methods are declared synchronized.

package com.example.conc;

/**
 * A running total that several threads add to.
 */
public final class Conc002SynchronizedMethod {

  private int total;

  /**
   * Adds an amount to the total.
   *
   * @param amount the amount to add
   */
  public synchronized void addAmount(int amount) {
    total += amount;
  }

  /**
   * Gets the total so far.
   *
   * @return the total
   */
  public synchronized int getTotal() {
    return total;
  }
}
