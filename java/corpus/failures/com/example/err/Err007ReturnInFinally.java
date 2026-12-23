// java-kind: library
// A library with a return statement inside a finally block.

package com.example.err;

/**
 * Reads counts typed by users.
 */
public final class Err007ReturnInFinally {

  /**
   * Reads a count from text.
   *
   * @param text the text typed by the user
   * @return the count, or 0 if nothing was read
   */
  public static int parseCount(String text) {
    int count = 0;
    try {
      count = Integer.parseInt(text);
    } finally {
      return count;
    }
  }
}
