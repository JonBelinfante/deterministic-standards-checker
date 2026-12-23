// java-kind: library
// A library with a to-do comment that names a person and no ticket.

package com.example.cmt;

/**
 * Works out the tax on prices.
 */
public final class Cmt002TodoWithoutTicket {

  private static final long TAX_PERCENT = 20;
  private static final long PERCENT = 100;

  private Cmt002TodoWithoutTicket() {
  }

  /**
   * Calculates the tax on a price.
   *
   * @param price the price, in cents
   * @return the tax, in cents
   */
  public static long calculateTax(long price) {
    // TODO(sam): read the tax rate from the settings
    return price * TAX_PERCENT / PERCENT;
  }
}
