// java-kind: test
// A test class with a disabled test that gives no reason.

package com.example.test;

import java.time.LocalDate;
import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

final class Test001DisabledWithoutReasonTest {

  @Test
  void addsADayAtTheEndOfAMonth() {
    assertEquals(LocalDate.of(2026, 2, 1), LocalDate.of(2026, 1, 31).plusDays(1));
  }

  @Disabled
  @Test
  void addsAMonthToTheLastDayOfJanuary() {
    assertEquals(LocalDate.of(2026, 3, 1), LocalDate.of(2026, 1, 31).plusMonths(1));
  }
}
