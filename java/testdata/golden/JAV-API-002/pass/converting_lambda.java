// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;
import java.util.List;
import java.util.function.Supplier;

public class ConvertingLambda {
    public List<Instant> readAll(List<Date> dates) {
        return dates.stream().map(date -> date.toInstant()).toList();
    }

    public Instant read(Instant instant) {
        Supplier<Object> now = () -> new Date();
        now.get();
        return Date.from(instant).toInstant();
    }
}
