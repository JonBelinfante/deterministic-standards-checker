// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;

public class ConvertsReturnType {
    public Date toDate(Instant instant) {
        return Date.from(instant);
    }
}
