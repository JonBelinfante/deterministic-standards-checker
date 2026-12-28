// java-kind: library
// A library with a boolean parameter that decides which way a method works.

package com.example.func;

import java.util.Locale;

/**
 * Formats names for labels.
 */
public final class Func006FlagParameter {

  /**
   * Formats a name, in capitals or as it is.
   *
   * @param name the name
   * @param upper true to write the name in capitals
   * @return the formatted name
   */
  public static String formatName(String name, boolean upper) {
    if (upper) {
      return name.toUpperCase(Locale.ROOT);
    }
    return name;
  }

  /**
   * Formats a name with a title in front.
   *
   * @param title the title, such as "Dr"
   * @param name the name
   * @return the title and the name
   */
  public static String formatTitled(String title, String name) {
    return title + " " + name;
  }
}
