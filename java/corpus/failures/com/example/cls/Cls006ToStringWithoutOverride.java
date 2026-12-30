// java-kind: library
// A library with a toString method that has no @Override.

package com.example.cls;

/**
 * An item that can be shown in a list.
 */
public final class Cls006ToStringWithoutOverride {

  private final String name;

  /**
   * Creates an item.
   *
   * @param name the name of the item
   */
  public Cls006ToStringWithoutOverride(String name) {
    this.name = name;
  }

  /**
   * Writes the item as text.
   *
   * @return the text of the item
   */
  public String toString() {
    return "Item " + name;
  }
}
