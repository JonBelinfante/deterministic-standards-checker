// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class QueryInVariable {
    public ResultSet find(Statement statement, String id) throws SQLException {
        String sql = "SELECT name FROM account WHERE id = " + id;
        return statement.executeQuery(sql);
    }
}
