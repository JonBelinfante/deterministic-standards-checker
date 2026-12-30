// java-kind: library
// A library that makes threads in the ways the standard allows.

package com.example.threads;

import java.util.concurrent.ThreadFactory;

/**
 * Starts tasks on virtual threads, and makes named threads for a pool.
 */
public final class VirtualThreads implements ThreadFactory {

  private static final String WORKER_NAME = "worker";

  /**
   * Starts a task on a virtual thread.
   *
   * @param task the task to run
   * @return the thread that runs it
   */
  public Thread startTask(Runnable task) {
    return Thread.ofVirtual().start(task);
  }

  @Override
  public Thread newThread(Runnable task) {
    return new Thread(task, WORKER_NAME);
  }

  /**
   * Runs a task when the program shuts down.
   *
   * @param cleanup the task to run
   */
  public void registerCleanup(Runnable cleanup) {
    Runtime.getRuntime().addShutdownHook(new Thread(cleanup));
  }
}
