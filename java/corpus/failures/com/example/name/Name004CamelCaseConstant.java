// java-kind: library
// A library with a constant of type int named in camel case.

package com.example.name;

/**
 * Decides whether a failed action may be tried again.
 */
public final class Name004CamelCaseConstant {

  private static final int maxRetries = 3;

  /**
   * Tells whether another attempt is allowed.
   *
   * @param attempt the number of attempts made so far
   * @return true when the attempt count is below the limit
   */
  public static boolean isRetryAllowed(int attempt) {
    return attempt < maxRetries;
  }

  /**
   * Gives the number of attempts that are still allowed.
   *
   * @param attempt the number of attempts made so far
   * @return the attempts left, never below zero
   */
  public static int countAttemptsLeft(int attempt) {
    return Math.max(0, maxRetries - attempt);
  }
}
