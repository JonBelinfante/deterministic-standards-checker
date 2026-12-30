// java-kind: library
// A library with a public field that any caller can change.

package com.example.imm;

/**
 * Counts the visits to a page.
 */
public final class Imm002PublicMutableField {

  /** The number of visits so far. */
  public int visits;

  /**
   * Records one more visit.
   */
  public void increment() {
    visits++;
  }
}
