// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class FormattedConstantReceiver {
    private static final String TEMPLATE = "SELECT name FROM %s";
    private static final String TABLE = "account";

    public PreparedStatement find(Connection connection) throws SQLException {
        PreparedStatement first = connection.prepareStatement(TEMPLATE.formatted(TABLE));
        PreparedStatement second = connection.prepareStatement(Queries.TEMPLATE.formatted(Queries.TABLE));
        return first == null ? second : first;
    }
}
