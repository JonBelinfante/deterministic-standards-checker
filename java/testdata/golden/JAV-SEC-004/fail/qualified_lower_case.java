// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class QualifiedLowerCase {
    private final Config config = new Config();

    public PreparedStatement find(Connection connection) throws SQLException {
        return connection.prepareStatement("SELECT name FROM " + config.table + " WHERE id = ?");
    }

    private static final class Config {
        String table = "account";
    }
}
