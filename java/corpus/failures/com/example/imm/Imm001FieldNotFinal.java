// java-kind: library
// A library with a private field that is set in the constructor and never changes.

package com.example.imm;

/**
 * Builds greetings that open with a fixed word.
 */
public final class Imm001FieldNotFinal {

  private String salutation;

  /**
   * Creates a greeter.
   *
   * @param salutation the word that opens each greeting, such as "Hello"
   */
  public Imm001FieldNotFinal(String salutation) {
    this.salutation = salutation;
  }

  /**
   * Builds a greeting for a person.
   *
   * @param name the name of the person
   * @return the greeting
   */
  public String createGreeting(String name) {
    return salutation + ", " + name + "!";
  }
}
