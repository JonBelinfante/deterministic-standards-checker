// java-kind: library
// A library of word lists and counts, written with the collections of older Java.

package com.example.legacy;

import java.util.ArrayList;
import java.util.Hashtable;
import java.util.List;

/**
 * Counts words and joins and filters lists of words.
 */
public class OldCollections {

  private static final int MIN_LENGTH = 5;

  private final Hashtable<String, Integer> counts = new Hashtable<String, Integer>();

  /**
   * Counts one more use of a word.
   *
   * @param word the word
   */
  public void addWord(String word) {
    Integer old = counts.get(word);
    if (old == null) {
      counts.put(word, 1);
    } else {
      counts.put(word, old + 1);
    }
  }

  /**
   * Lists the words that have been counted.
   *
   * @return the words, in no particular order
   */
  public ArrayList<String> listWords() {
    return new ArrayList<String>(counts.keySet());
  }

  /**
   * Joins the names of a list.
   *
   * @param names the names
   * @return the names one after the other
   */
  public String joinNames(List names) {
    String result = "";
    for (int i = 0; i < names.size(); i++) {
      result = result + names.get(i);
    }
    return result;
  }

  /**
   * Keeps the words that are long enough.
   *
   * @param words the words
   * @return the long words
   */
  public List<String> findLongWords(List<String> words) {
    List<String> longWords = new ArrayList<>();
    for (String word : words) {
      if (word.length() >= MIN_LENGTH) {
        longWords.add(word);
      }
    }
    return longWords;
  }
}
