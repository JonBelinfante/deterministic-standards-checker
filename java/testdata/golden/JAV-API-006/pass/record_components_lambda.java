// java-kind: library

package com.example;

import java.lang.reflect.Method;
import java.util.List;
import java.util.function.Supplier;

public class RecordComponentsLambda {
    public void open(Class<?> type) {
        List.of(type.getRecordComponents()).forEach(component -> {
            component.getAccessor().setAccessible(true);
        });
    }

    public void read(Class<?> type, Method accessor) {
        Supplier<Object> parts = () -> type.getRecordComponents();
        accessor.setAccessible(true);
        parts.get();
    }
}
