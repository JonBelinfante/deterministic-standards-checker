// java-kind: library
// A library that ends the whole program from a method that is not main.

package com.example.api;

/**
 * Reports faults in the input of a program.
 */
public final class Api004ExitInLibrary {

  private Api004ExitInLibrary() {
  }

  /**
   * Prints a message and ends the program.
   *
   * @param message the text that says what is wrong
   */
  public static void stopOnError(String message) {
    System.err.println(message);
    System.exit(1);
  }
}
