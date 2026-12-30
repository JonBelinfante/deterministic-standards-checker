// java-kind: library
// A library whose Javadoc describes one of the two parameters of a method.

package com.example.doc;

/**
 * Joins names for display.
 */
public final class Doc003MissingParamTag {

  private Doc003MissingParamTag() {
  }

  /**
   * Joins two names with a slash.
   *
   * @param first the name that comes first
   * @return the two names, with a slash between them
   */
  public static String joinNames(String first, String second) {
    return first + "/" + second;
  }
}
