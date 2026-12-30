// java-kind: library
// A library that imports the whole of java.util with a wildcard.

package com.example.imp;

import java.util.*;

/**
 * Splits a text into words.
 */
public final class Imp001WildcardImport {

  /**
   * Splits a text at each space.
   *
   * @param text the text to split
   * @return the words in the order they appear
   */
  public static List<String> splitWords(String text) {
    return List.of(text.split(" "));
  }

  /**
   * Finds the distinct words of a text, in alphabetical order.
   *
   * @param text the text to split
   * @return the distinct words
   */
  public static Set<String> findDistinctWords(String text) {
    return new TreeSet<>(splitWords(text));
  }
}
