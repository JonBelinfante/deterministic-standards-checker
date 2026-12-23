// java-kind: library
// A library whose imports are not in sorted order.

package com.example.imp;

import java.util.Map;
import java.util.List;

/**
 * Reads the first word of a list and the size of the settings.
 */
public final class Imp004UnsortedImports {

  /**
   * Finds the first word of a list.
   *
   * @param words the words
   * @return the first word
   */
  public static String findFirstWord(List<String> words) {
    return words.get(0);
  }

  /**
   * Counts the settings in a map.
   *
   * @param settings the settings by name
   * @return the number of settings
   */
  public static int countSettings(Map<String, String> settings) {
    return settings.size();
  }
}
