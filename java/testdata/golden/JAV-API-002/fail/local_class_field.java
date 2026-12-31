// java-kind: library

package com.example;

import java.util.Date;

public class LocalClassField {
    public void run(Date date) {
        date.toInstant();
        class Local {
            private final Date copy = new Date();
        }
    }
}
