// java-kind: library
// A library with a method that carries a SuppressWarnings annotation.

package com.example.cmt;

import java.util.List;

/**
 * Converts values that arrive untyped.
 */
public final class Cmt004SuppressWarnings {

  private Cmt004SuppressWarnings() {
  }

  /**
   * Casts a value to a list of texts.
   *
   * @param value an object that is known to be a list of texts
   * @return the same object, as a list of texts
   */
  @SuppressWarnings("unchecked")
  public static List<String> castToStrings(Object value) {
    return (List<String>) value;
  }
}
