// java-kind: library
// A library that extends a String with += in a loop.

package com.example.idiom;

import java.util.List;

/**
 * Builds the text of a guest list.
 */
public final class Idiom011StringBuiltInLoop {

  /**
   * Lists the guests, one on each line.
   *
   * @param guests the names of the guests
   * @return the text of the list
   */
  public static String listGuests(List<String> guests) {
    String text = "";
    for (String guest : guests) {
      text += guest + "\n";
    }
    return text;
  }
}
