// java-kind: library
// A library whose type is not named like its file.

package com.example.struct;

/**
 * Checks whether a word is a palindrome.
 */
public final class Struct008RightName {

  /**
   * Checks whether a word reads the same backwards.
   *
   * @param word the word to check
   * @return true if the word is the same backwards
   */
  public static boolean isPalindrome(String word) {
    return new StringBuilder(word).reverse().toString().equals(word);
  }
}
