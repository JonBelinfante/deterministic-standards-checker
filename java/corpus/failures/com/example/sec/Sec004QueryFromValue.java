// java-kind: library
// A library that joins a name into the text of an SQL query.

package com.example.sec;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * Looks customers up in the database.
 */
public final class Sec004QueryFromValue {

  /**
   * Tells whether there is a customer with a name.
   *
   * @param connection the connection to the database
   * @param name the name to look for
   * @return true if there is one
   * @throws SQLException if the query fails
   */
  public static boolean hasCustomer(Connection connection, String name) throws SQLException {
    try (Statement statement = connection.createStatement();
        ResultSet rows =
            statement.executeQuery("SELECT id FROM customer WHERE name = '" + name + "'")) {
      return rows.next();
    }
  }
}
