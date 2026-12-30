// java-kind: library

package com.example;

import java.util.List;

public class RecordPatternRaw {
    record Box(Object content) {
    }

    boolean check(Object value) {
        return value instanceof Box(List items);
    }
}
