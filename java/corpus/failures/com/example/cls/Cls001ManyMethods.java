// java-kind: library
// A library with 16 methods of different names, none of them an accessor.

package com.example.cls;

/**
 * Small whole-number calculations.
 */
public final class Cls001ManyMethods {

  static int add(int left, int right) {
    return left + right;
  }

  static int divide(int left, int right) {
    return left / right;
  }

  static int negate(int value) {
    return -value;
  }

  static int increment(int value) {
    return value + 1;
  }

  static int decrement(int value) {
    return value - 1;
  }

  static int compare(int left, int right) {
    return Integer.compare(left, right);
  }

  static int calculateHalf(int value) {
    return value / 2;
  }

  static int calculateTwice(int value) {
    return value * 2;
  }

  static int calculateSquare(int value) {
    return value * value;
  }

  static int calculateCube(int value) {
    return value * value * value;
  }

  static int calculateAverage(int left, int right) {
    return (left + right) / 2;
  }

  static int calculateMaximum(int left, int right) {
    return Math.max(left, right);
  }

  static int calculateMinimum(int left, int right) {
    return Math.min(left, right);
  }

  static int calculateAbsolute(int value) {
    return Math.abs(value);
  }

  static int calculateSign(int value) {
    return Integer.signum(value);
  }

  static int calculateRemainder(int left, int right) {
    return left % right;
  }
}
