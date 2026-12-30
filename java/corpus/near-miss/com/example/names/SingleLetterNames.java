// java-kind: library
// A library with the single-letter names that the standard allows, and the type variables.

package com.example.names;

import java.util.List;

/**
 * Small helpers on text and lists.
 */
public final class SingleLetterNames {

  /**
   * Repeats a text.
   *
   * @param text the text to repeat
   * @param times how many copies to write
   * @return the copies, one after another
   */
  public static String repeatText(String text, int times) {
    StringBuilder builder = new StringBuilder();
    for (int i = 0; i < times; i++) {
      builder.append(text);
    }
    return builder.toString();
  }

  /**
   * Reads a whole number.
   *
   * @param text the digits
   * @return the number
   * @throws IllegalArgumentException if the text is not a number
   */
  public static int parseNumber(String text) {
    try {
      return Integer.parseInt(text);
    } catch (NumberFormatException e) {
      throw new IllegalArgumentException("not a number: " + text, e);
    }
  }

  /**
   * Picks the first item.
   *
   * @param items the items, at least one
   * @param <T> the type of the items
   * @return the first item
   */
  public static <T> T pickFirst(List<T> items) {
    return items.get(0);
  }

  /**
   * Describes a request of any type.
   *
   * @param request the request
   * @param <RequestT> the type of the request
   * @return a short description
   */
  public static <RequestT> String describeRequest(RequestT request) {
    return "request: " + request;
  }

  /**
   * Gives the width of a line of words, with one space after each.
   *
   * @param words the words of the line
   * @return the number of characters
   */
  public static int getWidth(List<String> words) {
    return words.stream().mapToInt(x -> x.length() + 1).sum();
  }
}
