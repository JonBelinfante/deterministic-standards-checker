// java-kind: library
// A library with a method that returns a List and returns null for no tags.

package com.example.opt;

import java.util.List;

/**
 * Reads tags written as a comma-separated text.
 */
public final class Opt001NullList {

  private Opt001NullList() {
  }

  /**
   * Splits a text of tags at the commas.
   *
   * @param text the tags, such as "red,green"
   * @return the tags, or null if the text is empty
   */
  public static List<String> splitTags(String text) {
    if (text.isEmpty()) {
      return null;
    }
    return List.of(text.split(","));
  }
}
