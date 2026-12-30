// java-kind: library

package com.example;

import java.sql.SQLException;
import java.sql.Statement;

public class ExecuteUpdate {
    public int remove(Statement statement, String id) throws SQLException {
        return statement.executeUpdate("DELETE FROM account WHERE id = " + id);
    }
}
