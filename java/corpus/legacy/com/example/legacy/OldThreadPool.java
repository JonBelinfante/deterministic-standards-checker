// java-kind: library
// A library that prints on threads it makes by hand, as code did before java.util.concurrent.

package com.example.legacy;

import java.util.List;
import java.util.Vector;

/**
 * Prints messages on threads that it makes and keeps itself.
 */
public class OldThreadPool {

  private final List<Thread> workers = new Vector<Thread>();

  /**
   * Prints a message on a new thread.
   *
   * @param message the message to print
   */
  public synchronized void showMessage(final String message) {
    Thread worker = new Thread(new Runnable() {
      public void run() {
        System.out.println(message);
      }
    });
    workers.add(worker);
    worker.start();
  }

  /**
   * Starts a thread that prints how many workers have been made.
   */
  public void startCounter() {
    new Counter(workers).start();
  }

  private static class Counter extends Thread {

    private final List<Thread> workers;

    Counter(List<Thread> workers) {
      this.workers = workers;
    }

    @Override
    public void run() {
      System.out.println("workers: " + workers.size());
    }
  }
}
