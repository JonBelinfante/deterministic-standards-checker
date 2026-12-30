// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class NameFirstOperand {
    public PreparedStatement find(Connection connection, String prefix) throws SQLException {
        return connection.prepareStatement(prefix + " WHERE id = ?");
    }
}
