// java-kind: library
// A library with a method that has five return statements.

package com.example.func;

/**
 * Names the age groups of customers.
 */
public final class Func005TooManyReturns {

  private static final int CHILD_LIMIT = 13;
  private static final int TEENAGER_LIMIT = 20;
  private static final int ADULT_LIMIT = 65;

  /**
   * Names the age group of a customer.
   *
   * @param age the age in years
   * @return the name of the group
   */
  public static String describeAge(int age) {
    if (age < 0) {
      return "invalid";
    }
    if (age < CHILD_LIMIT) {
      return "child";
    }
    if (age < TEENAGER_LIMIT) {
      return "teenager";
    }
    if (age < ADULT_LIMIT) {
      return "adult";
    }
    return "senior";
  }
}
