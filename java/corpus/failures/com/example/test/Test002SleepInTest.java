// java-kind: test
// A test class that sleeps while it waits for a task.

package com.example.test;

import java.util.concurrent.atomic.AtomicBoolean;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

final class Test002SleepInTest {

  @Test
  void aNewFlagIsNotSet() {
    assertFalse(new AtomicBoolean().get());
  }

  @Test
  void aTaskRunsInTheBackground() throws InterruptedException {
    AtomicBoolean finished = new AtomicBoolean();
    Thread.startVirtualThread(() -> finished.set(true));
    Thread.sleep(200);
    assertTrue(finished.get());
  }
}
