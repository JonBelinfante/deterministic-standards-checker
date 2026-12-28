// java-kind: library
// A library that joins a value into the format of String.format.

package com.example.api;

/**
 * Builds the headings of customer reports.
 */
public final class Api011FormatFromValue {

  /**
   * Builds the heading of a report.
   *
   * @param customer the name of the customer
   * @param orders the number of orders in the report
   * @return the heading
   */
  public static String buildHeading(String customer, int orders) {
    return String.format("Report for " + customer + ": %d orders", orders);
  }
}
