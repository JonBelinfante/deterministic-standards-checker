// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class FormatConstants {
    private static final String TABLE = "account";

    public PreparedStatement find(Connection connection) throws SQLException {
        PreparedStatement first = connection.prepareStatement(String.format("SELECT name FROM %s", TABLE));
        PreparedStatement second = connection.prepareStatement("SELECT name FROM %s".formatted(Queries.TABLE));
        PreparedStatement third = connection.prepareStatement(String.format("SELECT 1"));
        PreparedStatement fourth = connection.prepareStatement("SELECT 1".formatted());
        return first == null ? second : third == null ? fourth : first;
    }
}
