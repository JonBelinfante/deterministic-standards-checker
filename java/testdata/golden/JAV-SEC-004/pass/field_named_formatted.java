// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class FieldNamedFormatted {
    public ResultSet find(Statement statement, QueryConfig config) throws SQLException {
        return statement.executeQuery(config.formatted);
    }
}
