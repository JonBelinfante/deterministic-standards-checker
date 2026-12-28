// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class FormatOfOtherType {
    public ResultSet find(Statement statement, String id) throws SQLException {
        return statement.executeQuery(Other.format(id));
    }
}
