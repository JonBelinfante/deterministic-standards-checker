// java-kind: library
// A library that prints its result to System.out.

package com.example.api;

import java.util.List;

/**
 * Adds up the amounts of a till.
 */
public final class Api007PrintInLibrary {

  /**
   * Prints the total of some amounts.
   *
   * @param amounts the amounts, in cents
   */
  public static void printTotal(List<Integer> amounts) {
    int total = 0;
    for (int amount : amounts) {
      total += amount;
    }
    System.out.println("total " + total);
  }
}
