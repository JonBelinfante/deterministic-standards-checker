// java-kind: library

package com.example;

import java.lang.reflect.Method;
import java.lang.reflect.RecordComponent;

public class RecordComponents {
    private final Method first;

    public RecordComponents(Class<?> type) {
        this.first = type.getRecordComponents()[0].getAccessor();
        this.first.setAccessible(true);
    }

    public void run(Class<?> type) {
        for (RecordComponent component : type.getRecordComponents()) {
            Method accessor = component.getAccessor();
            accessor.setAccessible(true);
            accessor.trySetAccessible();
        }
    }
}
