// java-kind: application

package com.example;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

public class ApplicationKind {
    public static void main(String[] args) throws SQLException {
        Connection connection = DriverManager.getConnection(args[0]);
        connection.prepareStatement("SELECT name FROM account WHERE id = " + args[1]);
    }
}
