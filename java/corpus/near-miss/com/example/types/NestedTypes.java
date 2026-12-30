// java-kind: library
// A library with one top-level type that holds nested types and a local record.

package com.example.types;

import java.util.List;

/**
 * Sorts words into short and long ones.
 */
public final class NestedTypes {

  private static final int LONG_FROM = 6;

  /** How long a word is. */
  public enum Size {
    SHORT,
    LONG
  }

  /** A word with its size. */
  public record Sized(String word, Size size) {}

  /**
   * Gives the size of a word.
   *
   * @param word the word to measure
   * @return {@code LONG} from six letters up, else {@code SHORT}
   */
  public static Size getSize(String word) {
    return word.length() >= LONG_FROM ? Size.LONG : Size.SHORT;
  }

  /**
   * Pairs each word with its size.
   *
   * @param words the words
   * @return the sized words, in the order given
   */
  public static List<Sized> describeAll(List<String> words) {
    return words.stream().map(word -> new Sized(word, getSize(word))).toList();
  }

  /**
   * Counts the short and the long words.
   *
   * @param words the words
   * @return a text such as {@code 3 short, 1 long}
   */
  public static String summarise(List<String> words) {
    record Tally(int shortWords, int longWords) {}
    int longCount = 0;
    for (String word : words) {
      if (getSize(word) == Size.LONG) {
        longCount++;
      }
    }
    Tally tally = new Tally(words.size() - longCount, longCount);
    return tally.shortWords() + " short, " + tally.longWords() + " long";
  }
}
