// java-kind: library

package com.example;

import java.time.ZonedDateTime;
import java.util.GregorianCalendar;

public class ConvertsToZoned {
    public ZonedDateTime read(GregorianCalendar calendar) {
        return calendar.toZonedDateTime();
    }
}
