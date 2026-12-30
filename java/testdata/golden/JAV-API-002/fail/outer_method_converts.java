// java-kind: library

package com.example;

import java.util.Date;

public class OuterMethodConverts {
    public Runnable create(Date date) {
        date.toInstant();
        class Local {
            Object read() {
                return new Date();
            }
        }
        return new Runnable() {
            @Override
            public void run() {
                new Date();
            }
        };
    }
}
