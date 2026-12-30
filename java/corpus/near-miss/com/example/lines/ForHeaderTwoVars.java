// java-kind: library
// A library with for loops that declare two counters in the header.

package com.example.lines;

/**
 * Works on both ends of a text or an array at once.
 */
public final class ForHeaderTwoVars {

  /**
   * Counts the pairs of letters, one from each end, that are equal.
   *
   * @param text the text to look at
   * @return the number of equal pairs
   */
  public static int countMirrored(String text) {
    int pairs = 0;
    for (int i = 0, j = text.length() - 1; i < j; i++, j--) {
      if (text.charAt(i) == text.charAt(j)) {
        pairs++;
      }
    }
    return pairs;
  }

  /**
   * Reverses the letters in place.
   *
   * @param letters the letters to reverse
   */
  public static void reverseLetters(char[] letters) {
    for (int i = 0, j = letters.length - 1; i < j; i++, j--) {
      char held = letters[i];
      letters[i] = letters[j];
      letters[j] = held;
    }
  }
}
