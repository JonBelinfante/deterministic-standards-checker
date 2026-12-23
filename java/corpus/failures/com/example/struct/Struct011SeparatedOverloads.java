// java-kind: library
// A library whose overloads of formatValue are not declared next to each other.

package com.example.struct;

/**
 * Formats values for a report.
 */
public final class Struct011SeparatedOverloads {

  private static final String PREFIX = "#";

  /**
   * Formats a number.
   *
   * @param value the number
   * @return the number with the prefix
   */
  public static String formatValue(int value) {
    return PREFIX + value;
  }

  /**
   * Gives the prefix of every value.
   *
   * @return the prefix
   */
  public static String getPrefix() {
    return PREFIX;
  }

  /**
   * Formats a text.
   *
   * @param value the text
   * @return the text with the prefix
   */
  public static String formatValue(String value) {
    return PREFIX + value;
  }
}
