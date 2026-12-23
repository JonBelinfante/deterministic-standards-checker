// java-kind: library
// A library that counts the elements of a list with an unnamed variable, a Java 22 form.

package com.example.struct;

import java.util.List;

/**
 * Counts things in lists.
 */
public final class Struct002UnnamedVariable {

  /**
   * Counts the elements of a list by visiting each one.
   *
   * @param items the list to count
   * @return how many elements the list holds
   */
  public static int countItems(List<String> items) {
    int count = 0;
    for (String _ : items) {
      count++;
    }
    return count;
  }
}
