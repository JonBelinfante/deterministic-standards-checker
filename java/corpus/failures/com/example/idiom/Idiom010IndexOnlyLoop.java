// java-kind: library
// A library with a counting loop whose index is only used to read the list.

package com.example.idiom;

import java.util.List;

/**
 * Counts the letters in names.
 */
public final class Idiom010IndexOnlyLoop {

  /**
   * Adds up the lengths of a list of names.
   *
   * @param names the names to measure
   * @return the total number of letters
   */
  public static int countLetters(List<String> names) {
    int total = 0;
    for (int i = 0; i < names.size(); i++) {
      total += names.get(i).length();
    }
    return total;
  }
}
