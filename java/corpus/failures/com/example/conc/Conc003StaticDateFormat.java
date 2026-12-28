// java-kind: library
// A library that shares one SimpleDateFormat in a static field.

package com.example.conc;

import java.text.SimpleDateFormat;

/**
 * Formats the days of log entries.
 */
public final class Conc003StaticDateFormat {

  private static final SimpleDateFormat DAY_FORMAT = new SimpleDateFormat("yyyy-MM-dd");

  /**
   * Formats the day of a moment.
   *
   * @param millis the moment, in milliseconds since the start of 1970
   * @return the day, such as 2026-01-31
   */
  public static String formatDay(long millis) {
    return DAY_FORMAT.format(millis);
  }
}
