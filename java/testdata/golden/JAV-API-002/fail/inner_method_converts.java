// java-kind: library

package com.example;

import java.util.Date;

public class InnerMethodConverts {
    public Runnable create(Date date) {
        return new Runnable() {
            @Override
            public void run() {
                date.toInstant();
            }
        };
    }
}
