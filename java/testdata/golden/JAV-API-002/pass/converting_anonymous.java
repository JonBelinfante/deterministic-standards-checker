// java-kind: library

package com.example;

import java.util.Date;

public class ConvertingAnonymous {
    public Runnable create() {
        return new Runnable() {
            @Override
            public void run() {
                new Date().toInstant();
            }
        };
    }
}
