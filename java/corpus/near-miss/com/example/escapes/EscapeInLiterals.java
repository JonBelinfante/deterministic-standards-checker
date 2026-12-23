// java-kind: library
// A library that writes some characters as Unicode escapes, inside literals only.

package com.example.escapes;

/**
 * Builds a notice with characters that are hard to type.
 */
public final class EscapeInLiterals {

  private static final String LETTER_A = "\u0041";
  private static final char COPYRIGHT = '\u00a9';
  private static final String GREETING =
      """
      Caf\u00e9 %s
      """;

  /**
   * Gives the first letter of the alphabet.
   *
   * @return the letter, as a string
   */
  public static String getLetterA() {
    return LETTER_A;
  }

  /**
   * Formats a copyright notice.
   *
   * @param owner the name of the owner
   * @return the sign, a space and the name
   */
  public static String formatNotice(String owner) {
    return COPYRIGHT + " " + owner;
  }

  /**
   * Formats a greeting for a name.
   *
   * @param name the name to greet
   * @return the greeting, with no line break at the end
   */
  public static String formatGreeting(String name) {
    return GREETING.formatted(name).strip();
  }
}
