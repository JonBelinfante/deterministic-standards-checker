// java-kind: library
// A library with a line of more than 100 characters of code.

package com.example.lay;

/**
 * Builds the sentences of the welcome page.
 */
public final class Lay005LongLine {

  /**
   * Builds the welcome sentence for a visitor.
   *
   * @param name the name of the visitor
   * @param place the place the visitor comes from
   * @return the sentence
   */
  public static String buildWelcome(String name, String place) {
    String sentence = "Welcome, " + name + ", we are glad that you came all the way from " + place + " to see us.";
    return sentence;
  }
}
