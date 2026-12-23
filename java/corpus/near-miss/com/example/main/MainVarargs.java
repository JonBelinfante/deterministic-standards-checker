// java-kind: application
// An application whose main method takes its arguments as varargs.

package com.example.main;

import java.util.Locale;

/**
 * Prints each argument in upper case.
 */
public final class MainVarargs {

  /**
   * Prints each argument on its own line, in upper case.
   *
   * @param args the words to print
   */
  public static void main(String... args) {
    for (String word : args) {
      System.out.println(formatWord(word));
    }
  }

  private static String formatWord(String word) {
    return word.toUpperCase(Locale.ROOT);
  }
}
