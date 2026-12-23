// java-kind: library
// A library with a Map parameter that has no type arguments.

package com.example.type;

import java.util.Map;

/**
 * Reads tables of settings.
 */
public final class Type002RawType {

  /**
   * Counts the entries of a table.
   *
   * @param table the table
   * @return the number of entries
   */
  public static int countEntries(Map table) {
    return table.size();
  }

  /**
   * Counts the entries of a table of text settings.
   *
   * @param settings the settings by name
   * @return the number of entries
   */
  public static int countSettings(Map<String, String> settings) {
    return settings.size();
  }
}
