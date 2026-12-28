// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class OtherStringMethod {
    public ResultSet find(Statement statement, int id) throws SQLException {
        return statement.executeQuery(String.valueOf(id));
    }
}
