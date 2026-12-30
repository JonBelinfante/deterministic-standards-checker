// java-kind: library
// A library with array brackets after the parameter name.

package com.example.type;

/**
 * Adds up numbers.
 */
public final class Type004ArrayBracketsOnName {

  /**
   * Adds up the values of an array.
   *
   * @param values the values
   * @return the sum of the values
   */
  public static int addValues(int values[]) {
    int sum = 0;
    for (int value : values) {
      sum += value;
    }
    return sum;
  }

  /**
   * Finds the largest value of an array.
   *
   * @param values the values, with at least one
   * @return the largest value
   */
  public static int findLargest(int[] values) {
    int largest = values[0];
    for (int value : values) {
      largest = Math.max(largest, value);
    }
    return largest;
  }
}
