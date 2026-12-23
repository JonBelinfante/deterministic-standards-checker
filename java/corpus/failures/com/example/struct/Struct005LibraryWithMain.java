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
   * Prints an amount for a quick check by hand.
   *
   * @param args the amounts in cents
   */
  public static void main(String[] args) {
    for (String arg : args) {
      System.out.println(formatAmount(Integer.parseInt(arg)));
    }
  }
}
