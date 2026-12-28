// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class FormattedThisReceiver {
    private static final String SQL = "SELECT name FROM account WHERE code = '%s'";

    public ResultSet find(Statement statement) throws SQLException {
        return statement.executeQuery(this.SQL.formatted("a"));
    }
}
