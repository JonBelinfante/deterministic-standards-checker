// java-kind: library
// A library with a Unicode escape for a plus sign in code, outside any literal.

package com.example.lay;

/**
 * Steps counters on.
 */
public final class Lay007EscapeInCode {

  /**
   * Gives the number that follows a number.
   *
   * @param base the number
   * @return the next number
   */
  public static int getNext(int base) {
    int next = base \u002b 1;
    return next;
  }
}
