// java-kind: library
// A library that builds a plain-text report of orders, one line for each and a total at the end.

package com.example.reports;

import java.math.BigDecimal;
import java.util.Comparator;
import java.util.List;

/**
 * Formats a list of orders as a text report.
 */
public final class OrderReport {

  private static final String LINE_FORMAT = "%-12s %-20s %10s";

  /**
   * An order to put in the report.
   *
   * @param reference the reference of the order
   * @param customer the name of the customer
   * @param amount the amount of the order
   */
  public record Order(String reference, String customer, BigDecimal amount) {}

  /**
   * Builds the report.
   *
   * @param orders the orders to report, in any order
   * @return one line for each order, sorted by reference, and a last line with the total
   */
  public String buildReport(List<Order> orders) {
    List<Order> sorted = orders.stream().sorted(Comparator.comparing(Order::reference)).toList();
    StringBuilder report = new StringBuilder();
    for (Order order : sorted) {
      String line = formatLine(order.reference(), order.customer(), order.amount());
      report.append(line).append('\n');
    }
    report.append(formatLine("total", "", calculateTotal(orders)));
    return report.toString();
  }

  private String formatLine(String reference, String customer, BigDecimal amount) {
    return LINE_FORMAT.formatted(reference, customer, amount.toPlainString());
  }

  private BigDecimal calculateTotal(List<Order> orders) {
    return orders.stream().map(Order::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
  }
}
