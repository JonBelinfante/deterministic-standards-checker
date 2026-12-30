// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;

public class ConvertsNoReceiver {
    private long millis;

    public Instant read(Date date) {
        this.millis = date.getTime();
        return toInstant();
    }

    private Instant toInstant() {
        return Instant.ofEpochMilli(millis);
    }
}
