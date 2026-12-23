// java-kind: library
// A library with a catch clause that calls printStackTrace().

package com.example.err;

/**
 * Reads amounts typed by users.
 */
public final class Err003PrintStackTrace {

  /**
   * Reads an amount from text.
   *
   * @param text the text typed by the user
   * @return the amount, or 0 if the text is not a number
   */
  public static int parseAmount(String text) {
    try {
      return Integer.parseInt(text);
    } catch (NumberFormatException e) {
      e.printStackTrace();
      return 0;
    }
  }
}
