// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class SeveralOperands {
    public PreparedStatement find(Connection connection, String table, String id) throws SQLException {
        return connection.prepareStatement("SELECT name FROM " + table + " WHERE id = " + id);
    }
}
