// java-kind: library
// A library with a marker annotation written with empty parentheses.

package com.example.ann;

/**
 * Converts temperatures.
 */
public final class Ann002EmptyParentheses {

  private static final int FREEZING_FAHRENHEIT = 32;
  private static final double DEGREES_RATIO = 1.8;

  /**
   * Converts a temperature to Fahrenheit.
   *
   * @param celsius the temperature in Celsius
   * @return the temperature in Fahrenheit
   */
  public static double convertToFahrenheit(double celsius) {
    return celsius * DEGREES_RATIO + FREEZING_FAHRENHEIT;
  }

  /**
   * Converts a whole temperature to Fahrenheit, under the old name of the method.
   *
   * @param celsius the temperature in Celsius
   * @return the temperature in Fahrenheit, rounded
   * @deprecated use convertToFahrenheit
   */
  @Deprecated()
  public static long convertDegrees(int celsius) {
    return Math.round(convertToFahrenheit(celsius));
  }
}
