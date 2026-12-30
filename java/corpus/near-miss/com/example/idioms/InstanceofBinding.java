// java-kind: library
// A library with instanceof tests that are fine: a pattern, no cast, a cast of another name.

package com.example.idioms;

/**
 * Measures and describes values of unknown type.
 */
public final class InstanceofBinding {

  /**
   * Measures the length of a text.
   *
   * @param value the value to measure, if it is a text
   * @param fallback the value to measure if the first is not a text
   * @return the length of the text, or 0 if neither is a text
   */
  public int measureLength(Object value, Object fallback) {
    if (value instanceof CharSequence text) {
      return text.length();
    }
    if (fallback instanceof CharSequence) {
      return fallback.toString().length();
    }
    return 0;
  }

  /**
   * Describes a pair of values.
   *
   * @param first the first value
   * @param second the second value
   * @return the second value as a number, if the first is a number
   */
  public String describePair(Object first, Object second) {
    if (first instanceof Number && second != null) {
      Number other = (Number) second;
      return "number then " + other.intValue();
    }
    return "other";
  }
}
