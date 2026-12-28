// java-kind: library
// A library that also has a main method, which a library must not have.

package com.example.struct;

/**
 * Formats amounts of money for display.
 */
public final class Struct005LibraryWithMain {

  private static final int CENTS_PER_UNIT = 100;

  /**
   * Formats an amount in cents as units and cents.
   *
   * @param cents the amount in cents
   * @return the amount, such as "12.05"
   */
  public static String formatAmount(int cents) {
    int units = cents / CENTS_PER_UNIT;
    int rest = cents % CENTS_PER_UNIT;
    return String.format("%d.%02d", units, rest);
  }

  /**
   * Checks the format of one amount by hand.
   *
   * @param args the amount in cents, then the text expected for it
   */
  public static void main(String[] args) {
    String actual = formatAmount(Integer.parseInt(args[0]));
    if (!actual.equals(args[1])) {
      throw new IllegalStateException("expected " + args[1] + " but got " + actual);
    }
  }
}
