// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class FormatCall {
    public PreparedStatement find(Connection connection, String id) throws SQLException {
        return connection.prepareStatement(String.format("SELECT name FROM account WHERE id = %s", id));
    }
}
