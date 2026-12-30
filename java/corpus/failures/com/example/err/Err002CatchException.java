// java-kind: library
// A library with a catch of Exception that neither rethrows nor passes the exception on.

package com.example.err;

/**
 * Reads numbers typed by users.
 */
public final class Err002CatchException {

  /**
   * Writes a number in its plain form, or says there is none.
   *
   * @param text the text typed by the user
   * @return the number as text, or none
   */
  public static String describeNumber(String text) {
    try {
      return Integer.toString(Integer.parseInt(text));
    } catch (Exception e) {
      return "none";
    }
  }
}
