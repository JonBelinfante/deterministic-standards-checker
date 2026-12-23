// java-kind: library
// A library of text functions that were copied from other projects, with their habits.

package com.example.poor;

import java.util.List;

/**
 * Small functions on text.
 */
public final class CopiedUtilities {

  private static final long MAX_WIDTH = 5000l;

  private CopiedUtilities() {}

  /**
   * Aligns a text to the right by padding it on the left with spaces.
   *
   * @param s the text
   * @param width the width to reach
   * @return the padded text
   */
  public static String alignRight(String s, int width) {
    if (width > MAX_WIDTH) {
      throw new IllegalArgumentException("Width is too large: " + width);
    }
    StringBuilder padded = new StringBuilder();
    for (int i = s.length(); i < width; i++) {
      padded.append(' ');
    }
    padded.append(s);
    return padded.toString();
  }

  /**
   * Joins parts of a text with a separator.
   *
   * @param parts the parts
   * @param separator the text to put between two parts
   * @return the joined text
   */
  public static String joinParts(String parts[], String separator) {
    int count = 0, size = parts.length;
    StringBuilder joined = new StringBuilder();
    while (count < size) {
      joined.append(parts[count]); count++;
      if (count < size) {
        joined.append(separator);
      }
    }
    return joined.toString();
  }

  /**
   * Cuts a piece out of a text and wraps it.
   *
   * @param text the text
   * @param from the index of the first character of the piece
   * @param to the index after the last character of the piece
   * @param prefix the text to put before the piece
   * @param suffix the text to put after the piece
   * @param marker the text to put at the very end
   * @return the wrapped piece
   */
  public static String cutText(String text, int from, int to, String prefix, String suffix,
      String marker) {
    String body = text.substring(from, to);
    return prefix + body + suffix + marker;
  }
}
