// java-kind: library

package com.example;

import java.util.Date;

public class LocalClassConverts {
    public void run(Date date) {
        class Local {
            Object read() {
                return date.toInstant();
            }
        }
    }
}
