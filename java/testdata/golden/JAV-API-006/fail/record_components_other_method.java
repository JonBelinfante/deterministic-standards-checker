// java-kind: library

package com.example;

import java.lang.reflect.Method;
import java.lang.reflect.RecordComponent;

public class RecordComponentsOtherMethod {
    public void run(Class<?> type) {
        for (RecordComponent component : type.getRecordComponents()) {
            open(component.getAccessor());
        }
    }

    private void open(Method accessor) {
        accessor.setAccessible(true);
    }
}
