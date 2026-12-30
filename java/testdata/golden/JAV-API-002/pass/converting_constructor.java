// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;

public class ConvertingConstructor {
    private final Instant created;

    public ConvertingConstructor(Date created) {
        this.created = created.toInstant();
    }
}
