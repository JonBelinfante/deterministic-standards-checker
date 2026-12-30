// java-kind: library
// A library with a method that returns a String and returns null for an unknown name.

package com.example.opt;

/**
 * Looks up the colour codes of a few named colours.
 */
public final class Opt002NullString {

  private Opt002NullString() {
  }

  /**
   * Finds the code of a colour.
   *
   * @param name the name of the colour
   * @return the code, or null if the colour is not known
   */
  public static String findColour(String name) {
    if ("red".equals(name)) {
      return "#ff0000";
    }
    if ("green".equals(name)) {
      return "#00ff00";
    }
    return null;
  }
}
