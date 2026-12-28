// java-kind: library

package com.example;

import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class NoArguments {
    public ResultSet find(PreparedStatement statement, String id) throws SQLException {
        statement.setString(1, id);
        return statement.executeQuery();
    }
}
