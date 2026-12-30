// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class TextBlockConstantOperands {
    private static final String TABLE = "account";

    public PreparedStatement find(Connection connection) throws SQLException {
        PreparedStatement first = connection.prepareStatement("""
            SELECT name FROM """ + TABLE);
        PreparedStatement second = connection.prepareStatement("""
            SELECT name FROM %s""".formatted(TABLE));
        return first == null ? second : first;
    }
}
