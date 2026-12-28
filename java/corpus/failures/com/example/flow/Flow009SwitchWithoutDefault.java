// java-kind: library
// A library with a switch statement over strings that has no default.

package com.example.flow;

/**
 * Counts the jobs that are running.
 */
public final class Flow009SwitchWithoutDefault {

  private int started;
  private int finished;

  /**
   * Counts one event of a job.
   *
   * @param event the event: start or finish
   */
  public void countEvent(String event) {
    switch (event) {
      case "start" -> started++;
      case "finish" -> finished++;
    }
  }

  /**
   * Counts the jobs that have started and not finished.
   *
   * @return the number of running jobs
   */
  public int countRunning() {
    return started - finished;
  }
}
