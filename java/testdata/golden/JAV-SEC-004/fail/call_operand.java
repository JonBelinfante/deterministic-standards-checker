// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class CallOperand {
    public PreparedStatement find(Connection connection) throws SQLException {
        return connection.prepareStatement("SELECT name FROM " + tableName() + " WHERE id = 1");
    }

    private String tableName() {
        return "account";
    }
}
