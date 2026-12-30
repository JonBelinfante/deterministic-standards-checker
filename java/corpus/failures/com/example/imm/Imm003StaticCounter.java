// java-kind: library
// A library that hands out numbers from a static field that is not final.

package com.example.imm;

/**
 * Hands out the numbers that label new tickets.
 */
public final class Imm003StaticCounter {

  private static int lastId;

  private Imm003StaticCounter() {
  }

  /**
   * Hands out the next ticket number.
   *
   * @return a number that no earlier call returned
   */
  public static int allocateId() {
    lastId++;
    return lastId;
  }
}
