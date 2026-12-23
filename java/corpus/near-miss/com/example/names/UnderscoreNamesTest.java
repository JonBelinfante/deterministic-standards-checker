// java-kind: test
// Tests whose method names use underscores to separate what is checked from the condition.

package com.example.names;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

final class UnderscoreNamesTest {

  @Test
  void returnsZero_whenListIsEmpty() {
    assertEquals(0, sumOf(List.of()));
  }

  @Test
  void returnsTheValue_whenListHasOne() {
    assertEquals(7, sumOf(List.of(7)));
  }

  @Test
  void addsAllValues_whenListHasSeveral() {
    assertEquals(6, sumOf(List.of(1, 2, 3)));
  }

  private int sumOf(List<Integer> values) {
    return values.stream().mapToInt(Integer::intValue).sum();
  }
}
