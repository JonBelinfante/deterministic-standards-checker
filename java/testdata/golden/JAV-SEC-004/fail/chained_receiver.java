// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;

public class ChainedReceiver {
    public ResultSet find(Connection connection, String id) throws SQLException {
        return connection.createStatement().executeQuery("SELECT name FROM account WHERE id = " + id);
    }
}
