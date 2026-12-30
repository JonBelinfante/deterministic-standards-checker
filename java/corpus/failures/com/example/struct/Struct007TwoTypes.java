// java-kind: library
// A library file that declares two top-level types.

package com.example.struct;

/**
 * Gives labels for counts.
 */
public final class Struct007TwoTypes {

  /**
   * Gives a short label for a count.
   *
   * @param count the number of items
   * @return the label, such as "3 items"
   */
  public static String getLabel(int count) {
    return count + " items";
  }
}

/** Counts how many times it was asked. */
final class Struct007Counter {

  private int count;

  int increment() {
    count++;
    return count;
  }
}
