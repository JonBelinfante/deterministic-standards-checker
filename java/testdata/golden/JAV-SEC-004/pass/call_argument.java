// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class CallArgument {
    public ResultSet find(Statement statement, String id) throws SQLException {
        return statement.executeQuery(buildQuery(id));
    }

    public PreparedStatement prepare(Connection connection, String id) throws SQLException {
        return connection.prepareStatement(Queries.select(id));
    }

    private String buildQuery(String id) {
        return "SELECT name FROM account WHERE id = ?";
    }
}
