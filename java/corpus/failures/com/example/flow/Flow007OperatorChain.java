// java-kind: library
// A library with an if and else-if chain that compares one name with five characters.

package com.example.flow;

/**
 * Applies the operator of a small calculator.
 */
public final class Flow007OperatorChain {

  /**
   * Applies an arithmetic operator to two numbers.
   *
   * @param symbol the operator: plus, minus, times, divide or remainder
   * @param left the left operand
   * @param right the right operand
   * @return the result of the operation
   */
  public static int applyOperator(char symbol, int left, int right) {
    int result;
    if (symbol == '+') {
      result = left + right;
    } else if (symbol == '-') {
      result = left - right;
    } else if (symbol == '*') {
      result = left * right;
    } else if (symbol == '/') {
      result = left / right;
    } else if (symbol == '%') {
      result = left % right;
    } else {
      throw new IllegalArgumentException("Unknown operator: " + symbol);
    }
    return result;
  }
}
