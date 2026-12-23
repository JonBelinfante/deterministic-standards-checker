// java-kind: application
// An application that prints a table of Celsius degrees and the same in Fahrenheit.

package com.example.apps;

/**
 * Prints a Celsius to Fahrenheit table between two limits.
 */
public final class TemperatureTable {

  private static final int STEP = 10;
  private static final int FAHRENHEIT_OFFSET = 32;
  private static final int RATIO_NUMERATOR = 9;
  private static final int RATIO_DENOMINATOR = 5;
  private static final int EXIT_USAGE = 2;

  /**
   * Prints one line for every ten degrees from the first limit to the last.
   *
   * @param args two arguments: the first and the last Celsius degree, as whole numbers
   */
  public static void main(String[] args) {
    if (args.length != 2) {
      System.err.println("usage: TemperatureTable FIRST LAST");
      System.exit(EXIT_USAGE);
    }
    try {
      int first = Integer.parseInt(args[0]);
      int last = Integer.parseInt(args[1]);
      printTable(first, last);
    } catch (NumberFormatException e) {
      System.err.println("the limits must be whole numbers: " + e.getMessage());
      System.exit(EXIT_USAGE);
    }
  }

  private static void printTable(int first, int last) {
    for (int celsius = first; celsius <= last; celsius += STEP) {
      double fahrenheit = convertToFahrenheit(celsius);
      System.out.printf("%4d C = %6.1f F%n", celsius, fahrenheit);
    }
  }

  private static double convertToFahrenheit(int celsius) {
    return (double) celsius * RATIO_NUMERATOR / RATIO_DENOMINATOR + FAHRENHEIT_OFFSET;
  }
}
