// java-kind: library

package com.example;

import com.example.time.Date;

import java.time.Instant;
import java.time.LocalDate;
import java.util.Calendar;

public class FromOtherTypes {
    public void run(Calendar calendar, Instant instant) {
        Date.from(instant);
        LocalDate.from(instant);
        Calendar.from(instant);
        calendar.getInstant();
    }
}
