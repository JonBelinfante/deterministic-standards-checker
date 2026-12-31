// java-kind: library

package com.example;

import java.util.Date;

public class AnonymousClassField {
    public void run(Date date) {
        date.toInstant();
        Object holder = new Object() {
            private final Date copy = new Date();
        };
    }
}
