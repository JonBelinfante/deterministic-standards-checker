// java-kind: library
// A library with an if chain of three instanceof tests on one name.

package com.example.idiom;

/**
 * Describes values of unknown type.
 */
public final class Idiom007InstanceofChain {

  /**
   * Describes a value as text, a whole number or a ratio.
   *
   * @param value the value to describe
   * @return a sentence about the value
   */
  public static String describeValue(Object value) {
    if (value instanceof String text) {
      return "text of length " + text.length();
    } else if (value instanceof Integer number) {
      return "whole number " + number;
    } else if (value instanceof Double ratio) {
      return "ratio " + ratio;
    }
    return "something else";
  }
}
