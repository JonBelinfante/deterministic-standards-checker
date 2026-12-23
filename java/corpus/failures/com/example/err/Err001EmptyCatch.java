// java-kind: library
// A library with a catch clause that has nothing in it but a comment.

package com.example.err;

/**
 * Reads counts typed by users.
 */
public final class Err001EmptyCatch {

  /**
   * Reads a count from text.
   *
   * @param text the text typed by the user
   * @return the count, or 0 if the text is not a number
   */
  public static int parseCount(String text) {
    try {
      return Integer.parseInt(text);
    } catch (NumberFormatException e) {
      // the text is not a number
    }
    return 0;
  }
}
