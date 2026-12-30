// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class QualifiedConstantLowerFirst {
    private final Schema schema = new Schema();

    public PreparedStatement find(Connection connection) throws SQLException {
        return connection.prepareStatement("SELECT name FROM " + schema.ACCOUNT + " WHERE id = ?");
    }

    private static final class Schema {
        static final String ACCOUNT = "account";
    }
}
