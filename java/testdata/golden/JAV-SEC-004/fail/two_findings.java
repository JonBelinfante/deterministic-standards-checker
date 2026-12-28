// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class TwoFindings {
    public ResultSet both(Statement statement, String id) throws SQLException {
        statement.executeUpdate("DELETE FROM log WHERE id = " + id);
        return statement.executeQuery("SELECT name FROM account WHERE id = " + id);
    }
}
