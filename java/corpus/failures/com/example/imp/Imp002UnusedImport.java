// java-kind: library
// A library with an import that nothing in the file uses.

package com.example.imp;

import java.util.List;
import java.util.Locale;

/**
 * Formats titles for a report.
 */
public final class Imp002UnusedImport {

  /**
   * Formats a title in capitals.
   *
   * @param title the title
   * @return the title in upper case
   */
  public static String formatTitle(String title) {
    return title.toUpperCase(Locale.ROOT);
  }

  /**
   * Formats a title in lower case.
   *
   * @param title the title
   * @return the title in lower case
   */
  public static String formatSubtitle(String title) {
    return title.toLowerCase(Locale.ROOT);
  }
}
