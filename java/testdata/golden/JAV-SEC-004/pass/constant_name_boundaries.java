// java-kind: library

package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class ConstantNameBoundaries {
    private static final String T = "account";
    private static final String T2 = "log";
    private static final String ACCOUNT_2 = "audit";
    private static final String A_B_9 = "event";

    public PreparedStatement find(Connection connection) throws SQLException {
        return connection.prepareStatement("SELECT 1 FROM " + T + T2 + ACCOUNT_2 + A_B_9);
    }
}
