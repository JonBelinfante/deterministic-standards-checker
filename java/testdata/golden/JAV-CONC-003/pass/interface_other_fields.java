// java-kind: library

package com.example;

import java.time.format.DateTimeFormatter;

public interface InterfaceOtherFields {
    String PATTERN = "yyyy-MM-dd";
    DateTimeFormatter FORMAT = DateTimeFormatter.ofPattern(PATTERN);
}
