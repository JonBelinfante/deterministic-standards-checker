// java-kind: library
// A library that compares two java.util.Date values.

package com.example.api;

import java.util.Date;

/**
 * Compares the dates of events.
 */
public final class Api002DateComparison {

  private Api002DateComparison() {
  }

  /**
   * Tests whether one date is before another.
   *
   * @param first the first date
   * @param second the second date
   * @return true if the first date is before the second
   */
  public static boolean isBefore(Date first, Date second) {
    return first.before(second);
  }

  /**
   * Picks the later of two dates.
   *
   * @param first the first date
   * @param second the second date
   * @return the later date
   */
  public static Date pickLater(Date first, Date second) {
    return first.after(second) ? first : second;
  }
}
