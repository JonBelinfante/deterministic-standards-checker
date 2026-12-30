// java-kind: test
// Tests of LogFilter: which lines are kept for each minimum level.

package com.example.logs;

import java.util.List;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

final class LogFilterTest {

  @Test
  void filterLines_keepsTheLinesAtOrAboveTheMinimum() {
    LogFilter filter = new LogFilter(LogFilter.Level.WARN);
    List<String> lines = List.of("INFO started", "WARN disk nearly full", "ERROR disk full");
    List<String> kept = filter.filterLines(lines);
    assertEquals(List.of("WARN disk nearly full", "ERROR disk full"), kept);
  }

  @Test
  void filterLines_dropsDebugLinesWhenTheMinimumIsInfo() {
    LogFilter filter = new LogFilter(LogFilter.Level.INFO);
    List<String> kept = filter.filterLines(List.of("DEBUG cache miss", "INFO started"));
    assertEquals(List.of("INFO started"), kept);
  }

  @Test
  void filterLines_treatsALineWithoutALevelAsInfo() {
    LogFilter filter = new LogFilter(LogFilter.Level.INFO);
    List<String> kept = filter.filterLines(List.of("hello"));
    assertEquals(List.of("hello"), kept);
  }
}
