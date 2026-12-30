// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;

public class ConvertingInitialiser {
    private static final Instant START;

    static {
        START = new Date().toInstant();
    }
}
