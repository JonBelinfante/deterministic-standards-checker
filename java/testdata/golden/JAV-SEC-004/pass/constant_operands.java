// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class ConstantOperands {
    private static final String TABLE = "account";

    public PreparedStatement find(Connection connection) throws SQLException {
        return connection.prepareStatement(
                "SELECT name FROM " + TABLE + " WHERE " + Queries.ID_COLUMN + " = ?");
    }
}
