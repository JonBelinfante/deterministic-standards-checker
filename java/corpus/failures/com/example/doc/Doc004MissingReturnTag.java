// java-kind: library
// A library whose Javadoc has no @return tag for a method that returns a value.

package com.example.doc;

/**
 * Does small sums.
 */
public final class Doc004MissingReturnTag {

  private Doc004MissingReturnTag() {
  }

  /**
   * Computes the square of a number.
   *
   * @param value the number to square
   */
  public static int computeSquare(int value) {
    return value * value;
  }
}
