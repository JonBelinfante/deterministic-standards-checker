// java-kind: library
// A library with a public method that has no Javadoc comment.

package com.example.doc;

/**
 * Formats ratios for display.
 */
public final class Doc001NoJavadoc {

  private static final int PERCENT = 100;

  private Doc001NoJavadoc() {
  }

  public static String formatPercent(double ratio) {
    return Math.round(ratio * PERCENT) + "%";
  }
}
