// java-kind: library

package com.example;

import jakarta.persistence.EntityManager;
import jakarta.persistence.TypedQuery;

public class LaterArgument {
    private static final String SELECT_ALL = "SELECT a FROM Account a";

    public TypedQuery<Account> find(EntityManager entityManager, Class<Account> type) {
        return entityManager.createQuery(SELECT_ALL, type);
    }
}
