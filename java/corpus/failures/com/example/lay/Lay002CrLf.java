// java-kind: library
// A library whose lines end in CR LF.

package com.example.lay;

/**
 * Joins words.
 */
public final class Lay002CrLf {

  private static final String SEPARATOR = " ";

  static String joinWords(String first, String second) {
    return first + SEPARATOR + second;
  }
}
