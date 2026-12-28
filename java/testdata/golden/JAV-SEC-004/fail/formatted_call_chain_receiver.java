// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class FormattedCallChainReceiver {
    public ResultSet find(Statement statement) throws SQLException {
        return statement.executeQuery(Queries.get().SELECT.formatted("a"));
    }
}
