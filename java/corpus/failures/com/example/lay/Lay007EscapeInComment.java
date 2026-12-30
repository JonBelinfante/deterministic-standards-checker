// java-kind: library
// A library with a Unicode escape written in a comment, outside any literal.

package com.example.lay;

/**
 * Gives the symbol of the euro.
 */
public final class Lay007EscapeInComment {

  /**
   * Gives the symbol of the currency.
   *
   * @return the symbol
   */
  public static String getSymbol() {
    // The euro sign is \u20ac in Unicode.
    return "EUR";
  }
}
