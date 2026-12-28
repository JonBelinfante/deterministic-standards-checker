// java-kind: library

package com.example;

import jakarta.persistence.EntityManager;
import jakarta.persistence.Query;

public class CreateNativeQuery {
    public Query find(EntityManager entityManager, String id) {
        return entityManager.createNativeQuery("SELECT * FROM account WHERE id = " + id);
    }
}
