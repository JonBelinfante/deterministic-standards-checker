// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class TextBlockFormatted {
    public PreparedStatement find(Connection connection, String id) throws SQLException {
        return connection.prepareStatement("""
            SELECT name FROM account WHERE id = %s
            """.formatted(id));
    }
}
