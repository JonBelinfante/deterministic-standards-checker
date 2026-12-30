// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;

public class NoReceiverConstant extends BaseDao {
    private static final String SELECT_ALL = "SELECT name FROM account";
    private static final String TABLE = "account";

    public ResultSet findAll() throws SQLException {
        ResultSet first = executeQuery(SELECT_ALL);
        ResultSet second = executeQuery("SELECT name FROM " + TABLE);
        return first == null ? second : first;
    }
}
