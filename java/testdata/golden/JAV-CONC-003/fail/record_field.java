// java-kind: library

package com.example;

import java.text.SimpleDateFormat;

public record RecordField(int year) {
    private static SimpleDateFormat format;
}
