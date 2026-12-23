// java-kind: test
// Tests of RetryPolicy: a first success, a success after failures, and a failure that stays.

package com.example.retry;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Duration;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

final class RetryPolicyTest {

  @Test
  void runWithRetry_stopsAfterTheFirstSuccess() throws InterruptedException {
    RetryPolicy policy = new RetryPolicy(3, Duration.ZERO);
    AtomicInteger calls = new AtomicInteger();
    int attempts = policy.runWithRetry(calls::incrementAndGet);
    assertEquals(1, attempts);
    assertEquals(1, calls.get());
  }

  @Test
  void runWithRetry_triesAgainAfterAFailure() throws InterruptedException {
    RetryPolicy policy = new RetryPolicy(3, Duration.ZERO);
    AtomicInteger calls = new AtomicInteger();
    int attempts = policy.runWithRetry(() -> failTwice(calls));
    assertEquals(3, attempts);
  }

  @Test
  void runWithRetry_throwsTheFailureOfTheLastAttempt() {
    RetryPolicy policy = new RetryPolicy(2, Duration.ZERO);
    Runnable failing =
        () -> {
          throw new IllegalStateException("down");
        };
    assertThrows(IllegalStateException.class, () -> policy.runWithRetry(failing));
  }

  private void failTwice(AtomicInteger calls) {
    if (calls.incrementAndGet() <= 2) {
      throw new IllegalStateException("not yet");
    }
  }
}
