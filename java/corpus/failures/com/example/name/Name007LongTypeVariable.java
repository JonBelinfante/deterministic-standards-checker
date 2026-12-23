// java-kind: library
// A library with a type variable named like a type.

package com.example.name;

/**
 * Holds one value of any type.
 *
 * @param <Item> the type of the value
 */
public final class Name007LongTypeVariable<Item> {

  private final Item value;

  /**
   * Makes a holder for a value.
   *
   * @param value the value to hold
   */
  public Name007LongTypeVariable(Item value) {
    this.value = value;
  }

  /**
   * Gives the value that is held.
   *
   * @return the value
   */
  public Item getValue() {
    return value;
  }

  /**
   * Tells whether a value is held.
   *
   * @return true when the value is not null
   */
  public boolean isPresent() {
    return value != null;
  }
}
