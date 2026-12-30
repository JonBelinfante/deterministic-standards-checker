// java-kind: library
// A library with an if that returns true, followed by return false.

package com.example.flow;

/**
 * Tests ages of customers.
 */
public final class Flow003RedundantBooleanReturn {

  private static final int ADULT_AGE = 18;

  /**
   * Tells whether a customer is old enough to count as an adult.
   *
   * @param age the age in years
   * @return true if the age is at least the age of an adult
   */
  public static boolean isAdult(int age) {
    if (age >= ADULT_AGE) {
      return true;
    }
    return false;
  }
}
