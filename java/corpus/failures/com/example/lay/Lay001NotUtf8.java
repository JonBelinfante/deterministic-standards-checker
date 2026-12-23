// java-kind: library
// A library saved as Latin-1: café.

package com.example.lay;

/**
 * Joins words.
 */
public final class Lay001NotUtf8 {

  private static final String SEPARATOR = " ";

  static String joinWords(String first, String second) {
    return first + SEPARATOR + second;
  }
}
