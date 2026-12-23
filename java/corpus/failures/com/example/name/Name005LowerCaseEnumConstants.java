// java-kind: library
// A library with an enum whose constants are in lower case.

package com.example.name;

/**
 * How soon a task must be done.
 */
public enum Name005LowerCaseEnumConstants {
  low,
  medium,
  high;

  /**
   * Tells whether the task must be done at once.
   *
   * @return true for the high priority
   */
  public boolean isUrgent() {
    return this == high;
  }

  /**
   * Tells whether the task can wait for the next week.
   *
   * @return true for the low priority
   */
  public boolean canWait() {
    return this == low;
  }
}
