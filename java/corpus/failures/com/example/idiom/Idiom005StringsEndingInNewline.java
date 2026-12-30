// java-kind: library
// A library that joins three string literals, two of which end in a newline.

package com.example.idiom;

/**
 * Builds the heading of a report.
 */
public final class Idiom005StringsEndingInNewline {

  /**
   * Builds a heading with a rule under the title and a customer line.
   *
   * @param customer the name of the customer
   * @return the heading
   */
  public static String buildHeading(String customer) {
    String heading = "Order report\n" + "============\n" + "Customer: ";
    return heading + customer;
  }
}
