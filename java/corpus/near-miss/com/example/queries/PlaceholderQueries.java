// java-kind: library
// A library whose queries are joined from constants and literals, with placeholders for values.

package com.example.queries;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * Reads and writes the orders of customers.
 */
public final class PlaceholderQueries {

  private static final String SELECT_ORDER = "SELECT id, total FROM customer_order";

  /**
   * Tells whether an order exists.
   *
   * @param connection the connection to the database
   * @param id the number of the order
   * @return true if there is an order with that number
   * @throws SQLException if the query fails
   */
  public static boolean hasOrder(Connection connection, long id) throws SQLException {
    try (PreparedStatement statement =
        connection.prepareStatement(SELECT_ORDER + " WHERE id = ?")) {
      statement.setLong(1, id);
      try (ResultSet rows = statement.executeQuery()) {
        return rows.next();
      }
    }
  }

  /**
   * Adds an order for a customer.
   *
   * @param connection the connection to the database
   * @param customer the name of the customer
   * @param total the total of the order, in cents
   * @return the number of rows added
   * @throws SQLException if the order cannot be added
   */
  public static int addOrder(Connection connection, String customer, long total)
      throws SQLException {
    try (PreparedStatement statement =
        connection.prepareStatement(
            "INSERT INTO customer_order (customer, total) " + "VALUES (?, ?)",
            Statement.RETURN_GENERATED_KEYS)) {
      statement.setString(1, customer);
      statement.setLong(2, total);
      return statement.executeUpdate();
    }
  }
}
