// java-kind: library
// A library that builds a greeting with a string template, a preview form of Java 21.

package com.example.struct;

/**
 * Builds the greetings of the welcome page.
 */
public final class Struct002StringTemplate {

  /**
   * Builds the greeting for a visitor.
   *
   * @param name the name of the visitor
   * @param visits how many times the visitor came before
   * @return the greeting
   */
  public static String buildGreeting(String name, int visits) {
    return STR."Hello, \{name}! You have been here \{visits} times.";
  }
}
