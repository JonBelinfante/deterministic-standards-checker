// java-kind: library
// A library that runs an action again when it fails, up to a limit, waiting longer each time.

package com.example.retry;

import java.time.Duration;

/**
 * Retries an action that fails with an {@link IllegalStateException}.
 */
public final class RetryPolicy {

  private static final int BACKOFF_FACTOR = 2;

  private final int maxAttempts;
  private final Duration firstDelay;

  /**
   * Creates a policy.
   *
   * @param maxAttempts how many times to try, at least 1
   * @param firstDelay the wait after the first failure
   */
  public RetryPolicy(int maxAttempts, Duration firstDelay) {
    if (maxAttempts < 1) {
      throw new IllegalArgumentException("maxAttempts must be at least 1");
    }
    this.maxAttempts = maxAttempts;
    this.firstDelay = firstDelay;
  }

  /**
   * Runs the action until it succeeds or the attempts run out. The wait doubles after each
   * failure. The failure of the last attempt is not caught.
   *
   * @param action the action to run
   * @return the number of the attempt that succeeded, counted from 1
   * @throws InterruptedException if the thread is interrupted while it waits
   */
  public int runWithRetry(Runnable action) throws InterruptedException {
    Duration delay = firstDelay;
    for (int attempt = 1; attempt < maxAttempts; attempt++) {
      try {
        action.run();
        return attempt;
      } catch (IllegalStateException failure) {
        Thread.sleep(delay.toMillis());
        delay = delay.multipliedBy(BACKOFF_FACTOR);
      }
    }
    action.run();
    return maxAttempts;
  }
}
