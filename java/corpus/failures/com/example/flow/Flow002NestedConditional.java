// java-kind: library
// A library with a conditional expression inside another conditional expression.

package com.example.flow;

/**
 * Describes counts in words.
 */
public final class Flow002NestedConditional {

  private static final int FEW_LIMIT = 10;

  /**
   * Describes a count as none, few or many.
   *
   * @param count the count to describe
   * @return the word for the count
   */
  public static String describeCount(int count) {
    return count == 0 ? "none" : count < FEW_LIMIT ? "few" : "many";
  }
}
