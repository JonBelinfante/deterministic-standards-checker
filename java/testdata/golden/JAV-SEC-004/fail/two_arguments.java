// java-kind: library

package com.example;

import jakarta.persistence.EntityManager;
import jakarta.persistence.TypedQuery;

public class TwoArguments {
    public TypedQuery<Account> find(EntityManager entityManager, String id) {
        return entityManager.createQuery("SELECT a FROM Account a WHERE a.id = " + id, Account.class);
    }
}
