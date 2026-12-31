// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;

public class ConvertsNestedUse {
    public Object read(Instant instant, boolean now) {
        if (now) {
            return new Date();
        }
        return Date.from(instant);
    }
}
