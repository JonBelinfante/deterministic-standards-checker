// java-kind: library
// A library that tests a value with instanceof and then casts it.

package com.example.idiom;

/**
 * Measures values of unknown type.
 */
public final class Idiom004InstanceofThenCast {

  /**
   * Measures the length of a value that is a string.
   *
   * @param value the value to measure
   * @return the length of the text, or 0 if the value is not a string
   */
  public static int measureLength(Object value) {
    if (value instanceof String) {
      String text = (String) value;
      return text.length();
    }
    return 0;
  }
}
