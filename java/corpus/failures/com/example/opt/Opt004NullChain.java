// java-kind: library
// A library that tests an order, its customer and the name of the customer for null in one chain.

package com.example.opt;

/**
 * Asks questions about orders.
 */
public final class Opt004NullChain {

  private Opt004NullChain() {
  }

  /**
   * Tests whether an order names its customer.
   *
   * @param order the order to test
   * @return true if the order has a customer with a name
   */
  public static boolean hasCustomerName(Order order) {
    return order != null && order.customer() != null && order.customer().name() != null;
  }

  /**
   * An order.
   *
   * @param customer the customer who placed it
   */
  public record Order(Customer customer) {
  }

  /**
   * A customer.
   *
   * @param name the name of the customer
   */
  public record Customer(String name) {
  }
}
