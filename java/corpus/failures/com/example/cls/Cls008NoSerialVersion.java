// java-kind: library
// A library with a Serializable class that declares no serialVersionUID.

package com.example.cls;

import java.io.Serializable;

/**
 * A loyalty card that collects points.
 */
public final class Cls008NoSerialVersion implements Serializable {

  private final String owner;
  private int points;

  /**
   * Creates a card with no points.
   *
   * @param owner the name of the owner
   */
  public Cls008NoSerialVersion(String owner) {
    this.owner = owner;
  }

  /**
   * Adds points to the card.
   *
   * @param earned the points to add
   */
  public void addPoints(int earned) {
    points += earned;
  }

  /**
   * Describes the balance of the card.
   *
   * @return the owner and the points
   */
  public String describeBalance() {
    return owner + ": " + points;
  }
}
