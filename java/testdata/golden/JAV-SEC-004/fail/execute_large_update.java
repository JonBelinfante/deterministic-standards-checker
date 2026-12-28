// java-kind: library

package com.example;

import java.sql.SQLException;
import java.sql.Statement;

public class ExecuteLargeUpdate {
    public long remove(Statement statement, String id) throws SQLException {
        return statement.executeLargeUpdate("DELETE FROM account WHERE id = " + id);
    }
}
