// java-kind: library
// A library with the modifiers of a field in the wrong order.

package com.example.lay;

/**
 * Gives the greeting of the welcome page.
 */
public final class Lay011ModifierOrder {

  private final static String GREETING = "Welcome";

  /**
   * Gives the greeting.
   *
   * @return the greeting
   */
  public static String getGreeting() {
    return GREETING;
  }
}
