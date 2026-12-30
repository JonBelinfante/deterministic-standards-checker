// java-kind: library
// A library whose Javadoc has a @param tag with no description.

package com.example.doc;

import java.util.Locale;

/**
 * Formats labels for display.
 */
public final class Doc002EmptyParamTag {

  private Doc002EmptyParamTag() {
  }

  /**
   * Formats a label in capitals.
   *
   * @param text
   * @return the label in capitals
   */
  public static String formatLabel(String text) {
    return text.toUpperCase(Locale.ROOT);
  }
}
