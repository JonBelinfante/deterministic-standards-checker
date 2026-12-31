// java-kind: library

package com.example;

import java.time.Instant;
import java.util.Date;
import java.util.List;

public class ToInstantReference {
    public List<Instant> readAll(List<Date> dates) {
        return dates.stream().map(Date::toInstant).toList();
    }
}
