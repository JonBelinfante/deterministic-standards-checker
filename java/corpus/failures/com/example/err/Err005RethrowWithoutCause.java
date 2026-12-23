// java-kind: library
// A library that throws a RuntimeException from a catch clause without the cause.

package com.example.err;

/**
 * Reads ages typed by users.
 */
public final class Err005RethrowWithoutCause {

  /**
   * Reads an age from text.
   *
   * @param text the text typed by the user
   * @return the age
   */
  public static int parseAge(String text) {
    try {
      return Integer.parseInt(text);
    } catch (NumberFormatException e) {
      throw new RuntimeException("Not an age: " + text);
    }
  }
}
