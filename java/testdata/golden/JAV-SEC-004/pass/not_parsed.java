// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class NotParsed {
    public PreparedStatement find(Connection connection, String id) throws SQLException {
        PreparedStatement statement = connection.prepareStatement("SELECT name FROM account WHERE id = " + id);
        return
    }
}
