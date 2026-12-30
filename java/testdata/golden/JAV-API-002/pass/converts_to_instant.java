// java-kind: library

package com.example;

import java.nio.file.attribute.FileTime;
import java.time.Instant;
import java.util.Calendar;
import java.util.Date;

public class ConvertsToInstant {
    public Instant read(Date date) {
        Date copy = new Date(date.getTime());
        return copy.toInstant();
    }

    public Instant readTime(FileTime time) {
        Calendar.getInstance();
        return time.toInstant();
    }
}
