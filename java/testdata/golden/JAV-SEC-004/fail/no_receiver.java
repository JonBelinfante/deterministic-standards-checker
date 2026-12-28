// java-kind: library

package com.example;

import java.sql.ResultSet;
import java.sql.SQLException;

public class NoReceiver extends BaseDao {
    public ResultSet find(String id) throws SQLException {
        return executeQuery("SELECT name FROM account WHERE id = " + id);
    }
}
