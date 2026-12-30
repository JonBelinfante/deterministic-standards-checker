// java-kind: library
// A library with a final class that only holds two values, which is a record.

package com.example.idiom;

/**
 * A line of an order: the name of an item and how many were bought.
 */
public final class Idiom008ValueClassNotRecord {

  private final String name;
  private final int quantity;

  /**
   * Creates a line of an order.
   *
   * @param name the name of the item
   * @param quantity the number of items bought
   */
  public Idiom008ValueClassNotRecord(String name, int quantity) {
    this.name = name;
    this.quantity = quantity;
  }

  /**
   * Gives the name of the item.
   *
   * @return the name
   */
  public String name() {
    return name;
  }

  /**
   * Gives the number of items bought.
   *
   * @return the quantity
   */
  public int quantity() {
    return quantity;
  }
}
