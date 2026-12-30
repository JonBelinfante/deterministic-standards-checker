// java-kind: library
// A library with a method that nests four control statements.

package com.example.func;

import java.util.List;

/**
 * Compares two lists of names.
 */
public final class Func004DeepNesting {

  /**
   * Counts the names of the first list that also appear in the second list.
   *
   * @param left the first list of names
   * @param right the second list of names
   * @return the number of matches
   */
  public static int countMatches(List<String> left, List<String> right) {
    int matches = 0;
    for (String first : left) {
      if (!first.isEmpty()) {
        for (String second : right) {
          if (first.equals(second)) {
            matches++;
          }
        }
      }
    }
    return matches;
  }
}
