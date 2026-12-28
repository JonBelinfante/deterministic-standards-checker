// java-kind: library
// A library that calls wait() under an if instead of in a loop.

package com.example.conc;

/**
 * A gate that threads wait at until it opens.
 */
public final class Conc004WaitWithoutLoop {

  private final Object lock = new Object();
  private boolean opened;

  /** Opens the gate and lets every waiting thread through. */
  public void openGate() {
    synchronized (lock) {
      opened = true;
      lock.notifyAll();
    }
  }

  /**
   * Waits until the gate is open.
   *
   * @throws InterruptedException if the thread is interrupted while it waits
   */
  public void awaitGate() throws InterruptedException {
    synchronized (lock) {
      if (!opened) {
        lock.wait();
      }
    }
  }
}
