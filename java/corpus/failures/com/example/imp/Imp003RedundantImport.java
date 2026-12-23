// java-kind: library
// A library that imports a type of java.lang by name.

package com.example.imp;

import java.lang.StringBuilder;

/**
 * Joins words into a line.
 */
public final class Imp003RedundantImport {

  /**
   * Joins two words with a space between them.
   *
   * @param first the first word
   * @param second the second word
   * @return the two words as one line
   */
  public static String joinWords(String first, String second) {
    StringBuilder line = new StringBuilder();
    line.append(first).append(' ').append(second);
    return line.toString();
  }

  /**
   * Joins a word to itself, as a stutter.
   *
   * @param word the word
   * @return the word twice, with a hyphen between
   */
  public static String joinStutter(String word) {
    return new StringBuilder(word).append('-').append(word).toString();
  }
}
