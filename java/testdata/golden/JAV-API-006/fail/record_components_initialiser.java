// java-kind: library

package com.example;

import java.lang.reflect.RecordComponent;

public class RecordComponentsInitialiser {
    static {
        for (RecordComponent component : Point.class.getRecordComponents()) {
            component.getAccessor().setAccessible(true);
        }
    }

    private record Point(int left, int top) {
    }
}
