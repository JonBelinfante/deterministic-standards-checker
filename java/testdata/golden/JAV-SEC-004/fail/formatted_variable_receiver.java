// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class FormattedVariableReceiver {
    private static final String TABLE = "account";

    public PreparedStatement find(Connection connection, String template) throws SQLException {
        return connection.prepareStatement(template.formatted(TABLE));
    }
}
