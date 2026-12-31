// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;

public class BesideConvertingMethod {
    private Date created;

    public Instant read() {
        return created.toInstant();
    }

    public void update(Date value) {
        this.created = value;
    }
}
