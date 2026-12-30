// java-kind: library
// A library with fields that are not final on purpose: assigned in a method, or annotated.

package com.example.state;

/**
 * A job that moves from new to done.
 */
public final class FieldAssignedLater {

  /** The number of steps, kept under its old name for existing callers. */
  @Deprecated
  public int oldSteps;

  private String status = "new";
  private int steps = 0;

  /** Moves the job one step on. */
  public void advance() {
    status = status.equals("new") ? "open" : "done";
    steps++;
  }

  /**
   * Gives the status.
   *
   * @return new, open or done
   */
  public String getStatus() {
    return status;
  }

  /**
   * Gives the number of steps taken.
   *
   * @return the steps
   */
  public int getSteps() {
    return steps;
  }
}
