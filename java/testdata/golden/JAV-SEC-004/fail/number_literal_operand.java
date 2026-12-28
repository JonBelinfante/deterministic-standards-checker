// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class NumberLiteralOperand {
    public PreparedStatement find(Connection connection) throws SQLException {
        return connection.prepareStatement("SELECT name FROM account LIMIT " + 10);
    }
}
