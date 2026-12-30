// java-kind: library
// A library with an anonymous Comparator that declares only compare.

package com.example.lambda;

import java.util.Comparator;
import java.util.List;

/**
 * Sorts lists of names.
 */
public final class Lambda001AnonymousComparator {

  /**
   * Sorts names from the shortest to the longest.
   *
   * @param names the names to sort, changed in place
   */
  public static void sortByLength(List<String> names) {
    names.sort(new Comparator<String>() {
      @Override
      public int compare(String first, String second) {
        return Integer.compare(first.length(), second.length());
      }
    });
  }
}
