// java-kind: library
// A library whose overloads sit side by side, with another method between two names.

package com.example.overloads;

/**
 * Formats and joins small values for display.
 */
public final class AdjacentOverloads {

  /**
   * Formats an amount.
   *
   * @param amount the amount in whole units
   * @return the amount with the word units
   */
  public static String format(int amount) {
    return amount + " units";
  }

  /**
   * Formats an amount with its unit.
   *
   * @param amount the amount
   * @param unit the name of the unit
   * @return the amount and the unit, with a space between
   */
  public static String format(int amount, String unit) {
    return amount + " " + unit;
  }

  /**
   * Says how a value is shown.
   *
   * @param name the name of the value
   * @return a sentence about the name
   */
  public static String describe(String name) {
    return "shown as " + name;
  }

  /**
   * Joins two words with a dash.
   *
   * @param first the first word
   * @param second the second word
   * @return the two words, joined
   */
  public static String join(String first, String second) {
    return first + "-" + second;
  }

  /**
   * Joins three words with dashes.
   *
   * @param first the first word
   * @param second the second word
   * @param third the third word
   * @return the three words, joined
   */
  public static String join(String first, String second, String third) {
    return join(join(first, second), third);
  }
}
