// java-kind: library
// A library with arrow switches that are fine: an int with a default, and an enum from the JDK.

package com.example.idioms;

import java.time.DayOfWeek;

/**
 * Describes levels and days.
 */
public final class ArrowSwitches {

  /**
   * Describes a volume level.
   *
   * @param level 0, 1 or 2
   * @return the name of the level
   */
  public String describeLevel(int level) {
    return switch (level) {
      case 0 -> "off";
      case 1 -> "low";
      case 2 -> "high";
      default -> "unknown";
    };
  }

  /**
   * Tells whether a day is a day off.
   *
   * @param day the day of the week
   * @return true for Saturday and Sunday
   */
  public boolean isWeekend(DayOfWeek day) {
    return switch (day) {
      case SATURDAY, SUNDAY -> true;
      default -> false;
    };
  }
}
