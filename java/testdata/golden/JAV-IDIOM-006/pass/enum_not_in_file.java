// java-kind: library

package com.example;

import java.time.DayOfWeek;

public class EnumNotInFile {
    boolean rest(DayOfWeek day) {
        return switch (day) {
            case SATURDAY, SUNDAY -> true;
            case MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY -> false;
            default -> false;
        };
    }
}
