// java-kind: test
// Tests of OrderReport: the lines come out by reference, and a total ends the report.

package com.example.reports;

import java.math.BigDecimal;
import java.util.List;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

final class OrderReportTest {

  private final OrderReport report = new OrderReport();

  @Test
  void buildReport_listsTheOrdersByReference() {
    List<OrderReport.Order> orders =
        List.of(
            new OrderReport.Order("B-2", "Binnie", new BigDecimal("5.00")),
            new OrderReport.Order("A-1", "Alma", new BigDecimal("12.50")));
    List<String> lines = report.buildReport(orders).lines().toList();
    assertEquals(3, lines.size());
    assertTrue(lines.get(0).startsWith("A-1"));
    assertTrue(lines.get(1).startsWith("B-2"));
  }

  @Test
  void buildReport_endsWithTheTotal() {
    List<OrderReport.Order> orders =
        List.of(
            new OrderReport.Order("A-1", "Alma", new BigDecimal("12.50")),
            new OrderReport.Order("B-2", "Binnie", new BigDecimal("5.00")));
    List<String> lines = report.buildReport(orders).lines().toList();
    assertTrue(lines.get(2).startsWith("total"));
    assertTrue(lines.get(2).endsWith("17.50"));
  }

  @Test
  void buildReport_showsAZeroTotalForNoOrders() {
    String text = report.buildReport(List.of());
    assertTrue(text.startsWith("total"));
    assertTrue(text.endsWith(" 0"));
  }
}
