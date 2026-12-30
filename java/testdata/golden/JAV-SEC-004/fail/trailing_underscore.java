// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class TrailingUnderscore {
    private static final String TABLE_ = "account";

    public PreparedStatement find(Connection connection) throws SQLException {
        return connection.prepareStatement("SELECT name FROM " + TABLE_ + " WHERE id = ?");
    }
}
