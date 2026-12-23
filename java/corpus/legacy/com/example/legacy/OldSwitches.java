// java-kind: library
// A library that picks by value with colon switches, instanceof chains and casts.

package com.example.legacy;

/**
 * Prints days and describes values, the way code did before Java 17.
 */
public class OldSwitches {

  /** The days a shop is open. */
  public enum Day { MONDAY, TUESDAY, SATURDAY }

  /**
   * Prints a line about a day.
   *
   * @param day the day
   */
  public void printDay(Day day) {
    switch (day) {
      case MONDAY:
        System.out.println("start of the week");
        break;
      case TUESDAY:
        System.out.println("second day");
        break;
      case SATURDAY:
        System.out.println("weekend");
        break;
      default:
        System.out.println("closed");
        break;
    }
  }

  /**
   * Describes a value by its type.
   *
   * @param value the value
   * @return a short description
   */
  public String describeValue(Object value) {
    if (value instanceof String) {
      return "text of " + ((String) value).length();
    } else if (value instanceof Integer) {
      return "number " + ((Integer) value + 1);
    } else if (value instanceof Boolean) {
      return "flag " + ((Boolean) value).toString();
    }
    return "something else";
  }

  /**
   * Describes the opening rules.
   *
   * @return the rules, one on each line
   */
  public String describeRules() {
    return "Open on Monday\n" + "Open on Tuesday\n" + "Closed on Sunday";
  }
}
