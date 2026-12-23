// java-kind: library
// A library that starts a thread by hand with new Thread.

package com.example.conc;

/**
 * Runs tasks in the background.
 */
public final class Conc001NewThread {

  private Conc001NewThread() {
  }

  /**
   * Starts a task in a new thread.
   *
   * @param task the task to run
   * @return the thread that runs the task
   */
  public static Thread startWorker(Runnable task) {
    Thread worker = new Thread(task);
    worker.start();
    return worker;
  }
}
