// java-kind: library
// A library with two statements on one line.

package com.example.lay;

import java.io.PrintStream;

/**
 * Counts the vowels and consonants of a word.
 */
public final class Lay008TwoStatements {

  /**
   * Counts the vowels of a word.
   *
   * @param word the word
   * @param log the stream that is told of each vowel
   * @return the number of vowels
   */
  public static int countVowels(String word, PrintStream log) {
    int vowels = 0;
    for (char letter : word.toCharArray()) {
      if ("aeiou".indexOf(letter) >= 0) {
        vowels++; log.println("vowel: " + letter);
      }
    }
    return vowels;
  }
}
