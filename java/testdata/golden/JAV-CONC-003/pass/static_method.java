// java-kind: library

package com.example;

import java.text.SimpleDateFormat;
import java.util.Date;

public class StaticMethod {
    public static String format(Date date, SimpleDateFormat pattern) {
        return pattern.format(date);
    }

    public static SimpleDateFormat create() {
        return new SimpleDateFormat("yyyy-MM-dd");
    }
}
