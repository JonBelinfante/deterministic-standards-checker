// java-kind: library

package com.example;

import jakarta.persistence.EntityManager;
import java.sql.SQLException;
import java.sql.Statement;

public class OtherMethods {
    public void run(Statement statement, EntityManager entityManager, String id) throws SQLException {
        statement.execute("DELETE FROM account WHERE id = " + id);
        statement.addBatch("DELETE FROM log WHERE id = " + id);
        entityManager.createNamedQuery("find" + id);
        statement.executeQueries("SELECT name FROM account WHERE id = " + id);
    }
}
