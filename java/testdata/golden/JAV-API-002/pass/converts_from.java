// java-kind: library

package com.example;

import java.time.Instant;
import java.time.ZonedDateTime;
import java.util.Date;
import java.util.GregorianCalendar;

public class ConvertsFrom {
    public Date create(Instant instant) {
        return Date.from(instant);
    }

    public GregorianCalendar create(ZonedDateTime time) {
        return GregorianCalendar.from(time);
    }

    public java.util.Date createDate(Instant instant) {
        return java.util.Date.from(instant);
    }

    public java.util.GregorianCalendar createCalendar(ZonedDateTime time) {
        return java.util.GregorianCalendar.from(time);
    }
}
