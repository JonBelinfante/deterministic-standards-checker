// java-kind: library
// A library that makes a list in a loop that only adds one element for each element.

package com.example.idiom;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Changes the case of names.
 */
public final class Idiom009LoopBuildingList {

  /**
   * Writes each name in capitals.
   *
   * @param names the names to convert
   * @return the names in capitals, in the same order
   */
  public static List<String> convertToUpperCase(List<String> names) {
    List<String> result = new ArrayList<>();
    for (String name : names) {
      result.add(name.toUpperCase(Locale.ROOT));
    }
    return result;
  }
}
