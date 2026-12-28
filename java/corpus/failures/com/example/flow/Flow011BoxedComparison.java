// java-kind: library
// A library that compares two Long values with ==.

package com.example.flow;

/**
 * Compares customers by their numbers.
 */
public final class Flow011BoxedComparison {

  /**
   * Tells whether two customer numbers are the same.
   *
   * @param firstId the number of the first customer
   * @param secondId the number of the second customer
   * @return true if the numbers are the same
   */
  public static boolean isSameCustomer(Long firstId, Long secondId) {
    return firstId == secondId;
  }
}
