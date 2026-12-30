// java-kind: library
// A library with a Javadoc comment inside a method, before an if statement.

package com.example.doc;

/**
 * Counts the words of texts.
 */
public final class Doc005DanglingJavadoc {

  private Doc005DanglingJavadoc() {
  }

  /**
   * Counts the words in a text.
   *
   * @param text the text to count
   * @return the number of words
   */
  public static int countWords(String text) {
    /** A blank text has no words. */
    if (text.isBlank()) {
      return 0;
    }
    return text.trim().split("\\s+").length;
  }
}
