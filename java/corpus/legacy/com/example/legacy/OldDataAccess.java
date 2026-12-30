// java-kind: library
// A library that reads customer names from a database, in the style of older Java.

package com.example.legacy;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

/**
 * Reads customers from a database through JDBC.
 */
public class OldDataAccess {

  private String url = "jdbc:h2:mem:customers";

  /**
   * Reads the names of all customers.
   *
   * @return the names, or null if the database cannot be read
   * @throws Exception if the connection cannot be closed
   */
  public ArrayList<String> findNames() throws Exception {
    Connection connection = null;
    ArrayList<String> names = new ArrayList<String>();
    try {
      connection = DriverManager.getConnection(url);
      Statement statement = connection.createStatement();
      ResultSet rows = statement.executeQuery("select name from customers");
      while (rows.next()) {
        names.add(rows.getString(1));
      }
    } catch (Exception e) {
      e.printStackTrace();
      return null;
    } finally {
      if (connection != null) {
        connection.close();
      }
    }
    return names;
  }

  /**
   * Counts the names in a list.
   *
   * @param names the names
   * @return the number of names
   */
  public int countNames(List names) {
    return names.size();
  }
}
