// java-kind: library
// A library with arrow cases whose statement is on the same line as the label.

package com.example.lines;

/**
 * Counts the events of a door.
 */
public final class ArrowCaseOneLine {

  private int opened;
  private int closed;
  private int ignored;

  /**
   * Counts one event by its kind.
   *
   * @param kind {@code open}, {@code close} or anything else
   */
  public void countEvent(String kind) {
    switch (kind) {
      case "open" -> opened++;
      case "close" -> closed++;
      default -> ignored++;
    }
  }

  /**
   * Gives the change in the number of open doors that one event makes.
   *
   * @param kind {@code open}, {@code close} or anything else
   * @return 1 for an opening, -1 for a closing and 0 for the rest
   */
  public int getChange(String kind) {
    int gained = 0;
    int lost = 0;
    switch (kind) {
      case "open" -> gained = 1;
      case "close" -> lost = 1;
      default -> { }
    }
    return gained - lost;
  }

  /**
   * Gives the number of doors that are open.
   *
   * @return the openings minus the closings
   */
  public int getOpenCount() {
    return opened - closed;
  }

  /**
   * Gives the number of events that were not understood.
   *
   * @return the count of ignored events
   */
  public int getIgnoredCount() {
    return ignored;
  }
}
