// java-kind: library

package com.example;

import jakarta.persistence.EntityManager;
import jakarta.persistence.Query;

public class CreateQuery {
    public Query find(EntityManager entityManager, String id) {
        return entityManager.createQuery("SELECT a FROM Account a WHERE a.id = " + id);
    }
}
