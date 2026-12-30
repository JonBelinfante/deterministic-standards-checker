// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class OtherBuilders {
    public ResultSet find(Statement statement, String id) throws SQLException {
        statement.executeQuery("SELECT name FROM account WHERE id = ".concat(id));
        return statement.executeQuery(new StringBuilder("SELECT name FROM account WHERE id = ").append(id).toString());
    }
}
