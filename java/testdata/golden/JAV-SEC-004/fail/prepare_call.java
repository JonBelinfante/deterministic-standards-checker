// java-kind: library

package com.example;

import java.sql.CallableStatement;
import java.sql.Connection;
import java.sql.SQLException;

public class PrepareCall {
    public CallableStatement remove(Connection connection, String id) throws SQLException {
        return connection.prepareCall("{call remove_account(" + id + ")}");
    }
}
