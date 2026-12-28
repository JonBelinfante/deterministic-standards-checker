// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class ConstantNameArgument {
    private static final String SELECT_ALL = "SELECT name FROM account";

    public PreparedStatement prepare(Connection connection) throws SQLException {
        return connection.prepareStatement(Queries.SELECT_BY_ID);
    }

    public ResultSet all(Statement statement) throws SQLException {
        return statement.executeQuery(SELECT_ALL);
    }
}
