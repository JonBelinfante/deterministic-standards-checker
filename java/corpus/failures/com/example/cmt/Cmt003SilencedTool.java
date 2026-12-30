// java-kind: library
// A library with a comment that silences an analysis tool.

package com.example.cmt;

/**
 * Sorts values into sizes.
 */
public final class Cmt003SilencedTool {

  private static final int SMALL_LIMIT = 10;

  private Cmt003SilencedTool() {
  }

  /**
   * Tests whether a value is small.
   *
   * @param value the value to test
   * @return true if the value is below the limit for small values
   */
  public static boolean isSmall(int value) {
    return value < SMALL_LIMIT; // NOSONAR
  }
}
